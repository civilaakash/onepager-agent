"""Render a OnePager to Markdown or standalone HTML."""
from .schema import KEYS, TITLES, OnePager


def to_markdown(doc: OnePager) -> str:
    L = [f"# {doc.title}", ""]
    L.append(f"*Audience: {doc.audience}  |  Readiness: {doc.readiness()}/100 - {doc.verdict()}*")
    L.append("")
    for k in KEYS:
        body = (doc.sections.get(k) or "").strip() or "TBD"
        L += [f"## {TITLES[k]}", "", body, ""]
    if doc.open_questions:
        L += ["## Open questions", ""]
        L += [f"- {q}" for q in doc.open_questions]
        L.append("")
    miss = doc.missing()
    if miss:
        L += ["---", "",
              f"**Not yet answered ({len(miss)}):** " + ", ".join(TITLES[k] for k in miss), ""]
    return "\n".join(L)


def to_html(doc: OnePager) -> str:
    import html as _h
    r = doc.readiness()
    color = "#16794a" if r >= 85 else ("#8a6d1f" if r >= 60 else "#93312b")
    parts = [
        "<!doctype html><meta charset='utf-8'>",
        f"<title>{_h.escape(doc.title)}</title>",
        "<style>",
        "body{font:16px/1.6 -apple-system,Segoe UI,Roboto,sans-serif;max-width:760px;",
        "margin:44px auto;padding:0 20px;color:#16191d}",
        "h1{font-size:27px;margin:0 0 6px}h2{font-size:16px;margin:26px 0 8px;color:#17365D;",
        "text-transform:uppercase;letter-spacing:.06em}",
        f".badge{{display:inline-block;padding:3px 11px;border-radius:11px;font-size:12px;",
        f"background:{color};color:#fff;font-weight:600}}",
        "pre{white-space:pre-wrap;font:inherit;margin:0}",
        ".meta{color:#666;font-size:13px;margin-bottom:22px}",
        "ul{margin:6px 0 0 18px;padding:0}",
        "</style>",
        f"<h1>{_h.escape(doc.title)}</h1>",
        f"<div class='meta'>Audience: {_h.escape(doc.audience)} &nbsp;·&nbsp; ",
        f"<span class='badge'>Readiness {r}/100 - {_h.escape(doc.verdict())}</span></div>",
    ]
    for k in KEYS:
        body = (doc.sections.get(k) or "").strip() or "TBD"
        parts.append(f"<h2>{_h.escape(TITLES[k])}</h2><pre>{_h.escape(body)}</pre>")
    if doc.open_questions:
        parts.append("<h2>Open questions</h2><ul>")
        parts += [f"<li>{_h.escape(q)}</li>" for q in doc.open_questions]
        parts.append("</ul>")
    return "\n".join(parts)
