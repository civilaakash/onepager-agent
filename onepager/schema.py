"""One-pager structure, readiness scoring, and validation.

The section list is deliberately opinionated. A one-pager that cannot state its
problem, its evidence, its success measure and what it is NOT doing is not a
one-pager - it is a wish. Readiness scoring makes that gap visible instead of
letting it hide behind confident prose.
"""
from dataclasses import dataclass, field
from typing import Dict, List

# weight = how much this section matters to a reviewer deciding yes/no
SECTIONS = [
    ("summary",     "Summary",              10, "One sentence a busy exec can repeat accurately."),
    ("problem",     "Problem",              20, "Who hurts, how often, and what it costs them or us."),
    ("evidence",    "Evidence",             15, "Data, research or a quote. Not opinion."),
    ("proposal",    "Proposal",             15, "What we will build, in plain language."),
    ("measures",    "Success measures",     15, "A leading signal and a lagging outcome, with targets."),
    ("scope",       "Scope",                 5, "What is in this release."),
    ("non_goals",   "Non-goals",             8, "What we are explicitly NOT doing, so scope cannot drift."),
    ("risks",       "Risks & open decisions", 7, "What could sink this, and what is still undecided."),
    ("rollout",     "Rollout",               5, "How it reaches users and how we would roll back."),
]
WEIGHTS = {k: w for k, _, w, _ in SECTIONS}
TITLES = {k: t for k, t, _, _ in SECTIONS}
GUIDANCE = {k: g for k, _, _, g in SECTIONS}
KEYS = [k for k, _, _, _ in SECTIONS]

# A section is "unfilled" if it still holds a prompt rather than an answer.
PLACEHOLDER = "TBD"


@dataclass
class OnePager:
    title: str
    audience: str = "exec"
    sections: Dict[str, str] = field(default_factory=dict)
    open_questions: List[str] = field(default_factory=list)

    def filled(self) -> List[str]:
        out = []
        for k in KEYS:
            v = (self.sections.get(k) or "").strip()
            if v and PLACEHOLDER not in v:
                out.append(k)
        return out

    def missing(self) -> List[str]:
        return [k for k in KEYS if k not in self.filled()]

    def readiness(self) -> int:
        """0-100. Weighted by how much each section matters to a decision."""
        got = sum(WEIGHTS[k] for k in self.filled())
        return round(100 * got / sum(WEIGHTS.values()))

    def verdict(self) -> str:
        r = self.readiness()
        if r >= 85:
            return "Ready to review"
        if r >= 60:
            return "Draft - fill the gaps below before circulating"
        return "Early - not yet reviewable"
