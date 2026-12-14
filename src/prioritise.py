"""Rank companies by prospect priority and attach the sales angle.

The angle (why now / conversation / stakeholder role) is analyst judgement
written in data/angles.csv; every "why now" points at fact_ids so it can be
checked against SOURCES.csv.
"""
from __future__ import annotations

from facts import ROOT, facts_by_company, load_sources, load_universe, read_csv
from scoring import ND_GAP, Score, score_company

ANGLES = ROOT / "data" / "angles.csv"


def score_all(rows=None, universe=None) -> list[Score]:
    rows = load_sources() if rows is None else rows
    universe = load_universe() if universe is None else universe
    by = facts_by_company(rows)
    return [score_company(u["company"], by.get(u["company"], {})) for u in universe]


def rank(scores: list[Score], nd_gap: float = ND_GAP) -> list[Score]:
    return sorted(scores, key=lambda s: (-s.priority(nd_gap), -(s.maturity_index or 0), s.company))


MIN_COVERAGE = 4  # criteria scored out of 5 to be eligible for the call list


def eligible(s: Score) -> bool:
    return s.coverage >= MIN_COVERAGE


def top(scores: list[Score], n: int = 5, nd_gap: float = ND_GAP) -> list[str]:
    return [s.company for s in rank(scores, nd_gap) if eligible(s)][:n]


def watch_list(scores: list[Score], n: int = 5, nd_gap: float = ND_GAP) -> list[str]:
    """Not eligible, but would sit in the top n on priority alone."""
    ranked = rank(scores, nd_gap)[:n]
    return [s.company for s in ranked if not eligible(s)]


def load_angles() -> dict[str, dict[str, str]]:
    return {r["company"]: r for r in read_csv(ANGLES)}


if __name__ == "__main__":
    for i, s in enumerate(rank(score_all()), 1):
        crit = " ".join(f"{k}={'n/d' if v is None else v}" for k, v in s.criteria.items())
        flag = "" if eligible(s) else "  [research first]"
        print(f"{i:2d}. {s.company:18s} priority={s.priority():4.1f} maturity={s.maturity_index} "
              f"cov={s.coverage}/5 {crit}{flag}")
    print("top 5:", top(score_all()))
    print("watch list:", watch_list(score_all()))
    for g in (0.0, 3.0):
        print(f"top 5 if n/d gap = {g}:", top(score_all(), nd_gap=g))
