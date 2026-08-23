"""Run: python -m pytest tests/  (or: python tests/test_schema.py)"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from onepager.schema import KEYS, OnePager, WEIGHTS
from onepager.generate import generate
from onepager.render import to_html, to_markdown


def test_weights_sum_to_100():
    assert sum(WEIGHTS.values()) == 100


def test_empty_is_zero_ready():
    assert OnePager(title="x").readiness() == 0


def test_placeholders_do_not_count_as_filled():
    doc = OnePager(title="x", sections={k: "TBD - not answered" for k in KEYS})
    assert doc.readiness() == 0
    assert len(doc.missing()) == len(KEYS)


def test_full_is_fully_ready():
    doc = OnePager(title="x", sections={k: "a real answer" for k in KEYS})
    assert doc.readiness() == 100
    assert doc.verdict() == "Ready to review"


def test_offline_generate_is_honest():
    doc = generate("Add offline mode to the mobile app", provider="offline")
    # offline mode must not fake content
    assert doc.readiness() == 0
    assert doc.open_questions
    assert all(k in doc.sections for k in KEYS)


def test_renderers_emit_every_section():
    doc = generate("Add offline mode", provider="offline")
    md, html = to_markdown(doc), to_html(doc)
    import html as _h
    from onepager.schema import TITLES
    for k in KEYS:
        assert TITLES[k] in md, f"markdown missing {k}"
        # renderer escapes entities, so compare against the escaped title
        assert _h.escape(TITLES[k]) in html, f"html missing {k}"


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn(); print(f"  PASS {fn.__name__}")
    print(f"\n{len(fns)}/{len(fns)} tests passed")
