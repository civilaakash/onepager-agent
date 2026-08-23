"""Model providers. Offline is the default so the tool works with no API key."""
import json
import os
from typing import Optional


class ProviderError(RuntimeError):
    pass


def _extract_json(text: str) -> dict:
    """Models like to wrap JSON in prose or fences. Recover the object."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ProviderError("model did not return a JSON object")
    return json.loads(text[start:end + 1])


def offline(system: str, user: str) -> dict:
    """No model. Returns the skeleton with the PM questions inline.

    This is not a fallback that produces junk - a structured set of the right
    questions is genuinely more useful than invented content, and it keeps the
    tool usable for anyone who clones the repo without keys.
    """
    from .prompts import QUESTIONS
    from .schema import KEYS, GUIDANCE
    out = {}
    for k in KEYS:
        qs = "\n".join(f"  - {q}" for q in QUESTIONS.get(k, []))
        out[k] = f"TBD - {GUIDANCE[k]}\n{qs}"
    out["open_questions"] = [
        "Offline mode: no model was used, so every section is a prompt, not an answer.",
        "Run with --provider openai|anthropic|ollama to draft content from the brief.",
    ]
    return out


def openai_chat(system: str, user: str, model: str = "gpt-4o-mini") -> dict:
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise ProviderError("OPENAI_API_KEY is not set")
    try:
        from openai import OpenAI
    except ImportError:
        raise ProviderError("pip install 'onepager-agent[llm]'")
    r = OpenAI(api_key=key).chat.completions.create(
        model=model, temperature=0.2,
        messages=[{"role": "system", "content": system},
                  {"role": "user", "content": user}],
    )
    return _extract_json(r.choices[0].message.content)


def anthropic_chat(system: str, user: str, model: str = "claude-sonnet-4-5") -> dict:
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        raise ProviderError("ANTHROPIC_API_KEY is not set")
    try:
        import anthropic
    except ImportError:
        raise ProviderError("pip install 'onepager-agent[llm]'")
    r = anthropic.Anthropic(api_key=key).messages.create(
        model=model, max_tokens=2000, temperature=0.2,
        system=system, messages=[{"role": "user", "content": user}],
    )
    return _extract_json(r.content[0].text)


def ollama_chat(system: str, user: str, model: str = "llama3.2") -> dict:
    """Local model via Ollama. No key, no data leaves the machine."""
    import urllib.request
    host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    payload = json.dumps({
        "model": model, "stream": False,
        "options": {"temperature": 0.2},
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user}],
    }).encode()
    req = urllib.request.Request(f"{host}/api/chat", data=payload,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            body = json.loads(resp.read())
    except Exception as e:
        raise ProviderError(f"could not reach Ollama at {host}: {e}")
    return _extract_json(body["message"]["content"])


PROVIDERS = {
    "offline": offline,
    "openai": openai_chat,
    "anthropic": anthropic_chat,
    "ollama": ollama_chat,
}


def run(provider: str, system: str, user: str, model: Optional[str] = None) -> dict:
    if provider not in PROVIDERS:
        raise ProviderError(f"unknown provider '{provider}'. Choose: {', '.join(PROVIDERS)}")
    fn = PROVIDERS[provider]
    if provider == "offline":
        return fn(system, user)
    return fn(system, user, model) if model else fn(system, user)
