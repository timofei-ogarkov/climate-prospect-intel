"""Apply rubric/MATURITY_RUBRIC.md to the sourced facts.

Each criterion returns an int 0-3 or None (n/d). Nothing here is entered by
hand: change a fact in SOURCES.csv and the score follows.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from facts import ND, number, value

CRITERIA = ["C1", "C2", "C3", "C4", "C5"]
CRITERIA_NAMES = {
    "C1": "GHG disclosure",
    "C2": "Targets & validation",
    "C3": "Progress vs baseline",
    "C4": "Renewable electricity",
    "C5": "Levers in place",
}
ND_GAP = 1.5  # neutral midpoint for unknowns in the priority score


def has_scope12(f) -> bool:
    if value(f, "scope12_t") not in (ND, "none"):
        return True
    return value(f, "scope1_t") != ND and value(f, "scope2_mb_t") != ND


def c1_disclosure(f) -> int | None:
    if value(f, "scope12_t") == "none":
        return 0
    if not has_scope12(f):
        return None
    cov = value(f, "scope3_coverage")
    if cov == "full":
        return 3
    if cov == "partial":
        return 2
    return 1


def c2_targets(f) -> int | None:
    value_chain_nz = value(f, "net_zero_target") != ND and value(f, "net_zero_scope") == "value_chain"
    validated = value(f, "sbti_status") == "validated"
    if value_chain_nz and validated:
        return 3
    if value_chain_nz or validated:
        return 2
    if value(f, "interim_target") == "none":
        return 0
    if any(value(f, k) != ND for k in ("interim_target", "net_zero_target", "climate_ambition")):
        return 1
    return None


def c3_progress(f) -> int | None:
    p = number(f, "progress_pct")
    if p is None:
        return None
    if p >= 50:
        return 3
    if p >= 25:
        return 2
    if p >= 0:
        return 1
    return 0


def c4_renewables(f) -> int | None:
    s = number(f, "renewable_share_pct")
    if s is None:
        return None
    if s >= 90:
        return 3
    if s >= 50:
        return 2
    if s > 0:
        return 1
    return 0


LEVERS = ("lever_ppa", "lever_onsite", "lever_efficiency")


def c5_levers(f) -> int | None:
    n = sum(value(f, k) == "yes" for k in LEVERS)
    return n or None


RULES = {"C1": c1_disclosure, "C2": c2_targets, "C3": c3_progress,
         "C4": c4_renewables, "C5": c5_levers}


@dataclass
class Score:
    company: str
    criteria: dict[str, int | None] = field(default_factory=dict)

    @property
    def scored(self) -> list[int]:
        return [v for v in self.criteria.values() if v is not None]

    @property
    def coverage(self) -> int:
        return len(self.scored)

    @property
    def nd_count(self) -> int:
        return len(CRITERIA) - self.coverage

    @property
    def maturity_index(self) -> int | None:
        if not self.scored:
            return None
        # round half up, so 92.5 -> 93 the way a person would round by hand
        return int(100 * sum(self.scored) / (3 * self.coverage) + 0.5)

    @property
    def low_confidence(self) -> bool:
        return self.nd_count >= 2

    def priority(self, nd_gap: float = ND_GAP) -> float:
        c2 = self.criteria["C2"] or 0
        gaps = 0.0
        for c in ("C3", "C4", "C5"):
            v = self.criteria[c]
            gaps += nd_gap if v is None else 3 - v
        return 2 * c2 + gaps


def score_company(company: str, f) -> Score:
    return Score(company, {c: RULES[c](f) for c in CRITERIA})


def fmt(v: int | None) -> str:
    return ND if v is None else str(v)
