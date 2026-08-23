"""onepager - CLI agent that turns a rough brief into a decision-ready one-pager."""
import argparse
import sys
from pathlib import Path

from . import __version__
from .generate import generate
from .providers import ProviderError
from .render import to_html, to_markdown
from .schema import TITLES


def _read_brief(args) -> str:
    if args.file:
        return Path(args.file).read_text(encoding="utf-8")
    if args.brief:
        return " ".join(args.brief)
    if not sys.stdin.isatty():
        return sys.stdin.read()
    return ""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        prog="onepager",
        description="Turn a rough product brief into a structured, decision-ready one-pager.",
        epilog="Examples:\n"
               "  onepager \"Add offline mode to the mobile app\"\n"
               "  onepager -f brief.md --audience eng --format html -o out.html\n"
               "  onepager -f brief.md --provider ollama --model llama3.2\n"
               "  cat brief.md | onepager --provider openai",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("brief", nargs="*", help="the brief, as text")
    ap.add_argument("-f", "--file", help="read the brief from a file")
    ap.add_argument("-o", "--out", help="write to a file instead of stdout")
    ap.add_argument("--title", default="", help="override the generated title")
    ap.add_argument("--audience", default="exec", choices=["exec", "eng", "design"])
    ap.add_argument("--provider", default="offline",
                    choices=["offline", "openai", "anthropic", "ollama"],
                    help="default offline: prints the question set, no API key needed")
    ap.add_argument("--model", help="override the provider's default model")
    ap.add_argument("--format", default="md", choices=["md", "html"])
    ap.add_argument("--strict", action="store_true",
                    help="exit non-zero if readiness < 85 (useful in CI)")
    ap.add_argument("--version", action="version", version=f"onepager-agent {__version__}")
    args = ap.parse_args(argv)

    brief = _read_brief(args).strip()
    if not brief:
        ap.error("no brief given. Pass text, use -f FILE, or pipe on stdin.")

    try:
        doc = generate(brief, args.title, args.audience, args.provider, args.model)
    except ProviderError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    out = to_html(doc) if args.format == "html" else to_markdown(doc)
    if args.out:
        Path(args.out).write_text(out, encoding="utf-8")
        print(f"wrote {args.out}  ({doc.readiness()}/100 - {doc.verdict()})", file=sys.stderr)
    else:
        print(out)

    miss = doc.missing()
    if miss:
        print(f"\n{len(miss)} section(s) still unanswered: "
              f"{', '.join(TITLES[k] for k in miss)}", file=sys.stderr)
    if args.strict and doc.readiness() < 85:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
