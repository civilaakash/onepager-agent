"""Brief -> OnePager."""
from .prompts import system_prompt, user_prompt
from .providers import run
from .schema import KEYS, OnePager


def generate(brief: str, title: str = "", audience: str = "exec",
             provider: str = "offline", model: str = None) -> OnePager:
    raw = run(provider, system_prompt(audience), user_prompt(brief), model)
    sections = {k: str(raw.get(k, "") or "").strip() for k in KEYS}
    oq = raw.get("open_questions") or []
    if isinstance(oq, str):
        oq = [oq]
    if not title:
        # a TBD summary is a prompt, not a title - fall back to the brief itself
        summary = (sections.get("summary") or "").strip()
        source = brief if (not summary or summary.startswith("TBD")) else summary
        first = source.strip().split("\n")[0]
        title = (first[:70] + "...") if len(first) > 70 else first or "Untitled proposal"
    return OnePager(title=title, audience=audience, sections=sections,
                    open_questions=[str(q) for q in oq])
