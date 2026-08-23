# onepager-agent

**A CLI agent that turns a rough product brief into a structured, decision-ready one-pager — and scores how ready it actually is.**

Most one-pagers fail review for the same reasons: no evidence, no success measure, and no stated non-goals. This tool makes those gaps impossible to hide. It generates the document *and* tells you what is still missing before anyone else sees it.

```bash
onepager "Add offline mode so users can keep editing on a plane" --audience exec
```

```
# Add offline mode so users can keep editing on a plane
*Audience: exec  |  Readiness: 78/100 - Draft - fill the gaps below before circulating*

## Summary
...
---
**Not yet answered (2):** Evidence, Non-goals
```

---

## Why this exists

I write and review a lot of product specs. The same three failures show up:

| Failure | What it looks like | What this tool does |
|---|---|---|
| Confident prose, no evidence | "Users love this" | Evidence is a scored section. Empty = visible gap. |
| No falsifiable measure | "Improve engagement" | Requires a **leading** signal and a **lagging** outcome |
| Scope drift | Non-goals missing | Non-goals carry weight in the readiness score |

The readiness score is weighted by what a reviewer actually decides on — Problem is worth 20 points, Scope is worth 5. You cannot reach "Ready to review" by filling in the easy sections.

## Install

```bash
git clone https://github.com/civilaakash/onepager-agent
cd onepager-agent
pip install -e .            # or: pip install -e '.[llm]' for OpenAI/Anthropic
```

Python 3.9+. **Zero required dependencies** — the core runs on the standard library.

## Usage

```bash
onepager "Ship a family plan for the subscription"      # brief as an argument
onepager -f brief.md --audience eng                     # from a file
cat brief.md | onepager --provider openai               # from stdin
onepager -f brief.md --format html -o proposal.html     # standalone HTML
onepager -f brief.md --strict                           # exit 1 if readiness < 85
```

| Flag | Purpose |
|---|---|
| `--audience exec\|eng\|design` | Changes the lens: business impact, constraints, or user moment |
| `--provider offline\|openai\|anthropic\|ollama` | `offline` is the default and needs no key |
| `--model` | Override the provider default |
| `--format md\|html` | Markdown or a standalone styled HTML page |
| `--strict` | Non-zero exit below 85 readiness — for CI on a specs repo |

### Providers

| Provider | Requires | Notes |
|---|---|---|
| `offline` *(default)* | nothing | Emits the structure with the PM question set inline |
| `openai` | `OPENAI_API_KEY` | Default `gpt-4o-mini` |
| `anthropic` | `ANTHROPIC_API_KEY` | Default `claude-sonnet-4-5` |
| `ollama` | Ollama running locally | Nothing leaves your machine |

**Offline mode does not fake content.** It returns every section as an explicit `TBD` plus the questions you should be answering, and scores itself 0/100. A structured set of the right questions beats invented content — and it means anyone can clone this and get value without a key.

## The guardrail that matters

The system prompt forbids invention:

> Never invent metrics, customer counts, research findings or quotes. If a fact is not in the brief, write TBD and add it to open questions.

Anything the model marks `TBD` is excluded from the readiness score and surfaced under **Open questions**. A model that hallucinates a metric makes the document *look* more complete; here it makes the score go **down**, because unanswered sections are counted as unanswered. The incentive points at honesty.

## Readiness scoring

| Section | Weight | Why |
|---|---:|---|
| Problem | 20 | If the problem is vague, nothing downstream matters |
| Evidence | 15 | Separates a bet from an opinion |
| Proposal | 15 | What we actually build |
| Success measures | 15 | Leading signal + lagging outcome |
| Summary | 10 | The line the exec repeats |
| Non-goals | 8 | The cheapest scope protection there is |
| Risks & open decisions | 7 | Surfaces the real blocker |
| Scope | 5 | |
| Rollout | 5 | Including how to roll back |

`≥85` Ready to review · `60–84` Draft · `<60` Early

## Architecture

```
onepager/
├── cli.py         argparse entry point, stdin/file/arg input
├── schema.py      section definitions, weights, readiness scoring
├── prompts.py     the PM question library + audience lenses
├── providers.py   offline | openai | anthropic | ollama, JSON recovery
├── generate.py    brief -> OnePager
└── render.py      Markdown / standalone HTML
```

Providers are a dict of `name -> callable`; adding one is a single function. Model output is parsed defensively — fenced blocks and surrounding prose are stripped before JSON parsing, because models wrap objects in prose more often than not.

## Examples

- [`examples/brief.md`](examples/brief.md) — a realistic rough brief
- [`examples/output-offline.md`](examples/output-offline.md) — generated output
- [`examples/output-offline.html`](examples/output-offline.html) — HTML render

## Tests

```bash
python3 tests/test_schema.py     # no pytest needed
```

Covers weight integrity, that `TBD` never counts as filled, that offline mode stays honest (0/100), and that both renderers emit every section.

## License

MIT
