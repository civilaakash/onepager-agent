"""The PM prompt library.

These are the questions a good reviewer asks in the first two minutes. Offline
mode surfaces them verbatim; LLM mode uses them to steer generation so the model
answers a product question rather than producing marketing copy.
"""
from .schema import SECTIONS

AUDIENCE_LENS = {
    "exec": "Lead with business impact and the decision being requested. Assume no product context.",
    "eng":  "Lead with the user problem and constraints. Be concrete about scope and edge cases.",
    "design": "Lead with the user and the moment of need. Describe the current experience honestly.",
}

QUESTIONS = {
    "summary":   ["What changes for the user if this ships?",
                  "What decision are you asking the reader to make?"],
    "problem":   ["Who specifically has this problem?",
                  "How often does it happen, and what does it cost?",
                  "What do they do today instead?"],
    "evidence":  ["What data or research shows this is real?",
                  "What is the strongest evidence against doing this?"],
    "proposal":  ["What is the smallest version that tests the bet?",
                  "Why this approach over the obvious alternative?"],
    "measures":  ["What moves within two weeks if this works? (leading)",
                  "What business outcome does it ladder to? (lagging)",
                  "What result would tell you the bet was wrong?"],
    "scope":     ["What is in this release?"],
    "non_goals": ["What are you explicitly not doing, and why?"],
    "risks":     ["What is the biggest risk?",
                  "What decision is still open, and who owns it?"],
    "rollout":   ["How does this reach users?",
                  "How would you roll it back?"],
}


def system_prompt(audience: str) -> str:
    lens = AUDIENCE_LENS.get(audience, AUDIENCE_LENS["exec"])
    return (
        "You are an experienced product manager writing a one-page proposal.\n"
        f"Audience: {audience}. {lens}\n\n"
        "Rules:\n"
        "- Plain language. No adjectives doing the work of evidence.\n"
        "- Never invent metrics, customer counts, research findings or quotes. "
        f"If a fact is not in the brief, write TBD and add it to open questions.\n"
        "- Every claim of impact needs a number or an explicit TBD.\n"
        "- Non-goals must be real exclusions, not disguised features.\n"
        "- Success measures need one leading signal and one lagging outcome.\n"
    )


def user_prompt(brief: str) -> str:
    body = [f"BRIEF:\n{brief}\n", "Write these sections. Answer the questions inside each."]
    for key, title, _, guidance in SECTIONS:
        qs = "; ".join(QUESTIONS.get(key, []))
        body.append(f"\n## {title}\n{guidance}\n(Consider: {qs})")
    body.append(
        "\nReturn valid JSON only: an object with keys "
        + ", ".join(f'"{k}"' for k, _, _, _ in SECTIONS)
        + ', plus "open_questions" (array of strings for anything you marked TBD).'
    )
    return "\n".join(body)
