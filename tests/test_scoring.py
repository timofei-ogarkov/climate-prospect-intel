"""Rubric thresholds, one test per boundary, plus two companies recalculated by hand."""
import pytest

from facts import facts_by_company, load_sources
from scoring import c1_disclosure, c2_targets, c3_progress, c4_renewables, c5_levers, score_company


def F(**kw):
    """Build a fact dict the way facts_by_company does."""
    return {k: {"value": str(v)} for k, v in kw.items()}


@pytest.mark.parametrize("facts,expected", [
    (F(scope12_t=1, scope3_coverage="full"), 3),
    (F(scope1_t=1, scope2_mb_t=1, scope3_coverage="full"), 3),
    (F(scope12_t=1, scope3_coverage="partial"), 2),
    (F(scope12_t=1), 1),
    (F(scope12_t="none"), 0),
    (F(scope1_t=1, scope3_coverage="full"), None),  # Scope 2 missing -> no Scope 1+2
    (F(), None),
])
def test_c1(facts, expected):
    assert c1_disclosure(facts) == expected


@pytest.mark.parametrize("facts,expected", [
    (F(net_zero_target=2045, net_zero_scope="value_chain", sbti_status="validated"), 3),
    (F(net_zero_target=2045, net_zero_scope="value_chain", sbti_status="not_validated"), 2),
    (F(net_zero_target=2040, net_zero_scope="operations", sbti_status="validated"), 2),
    (F(interim_target="-48% by 2030", sbti_status="not_validated"), 1),
    (F(net_zero_target=2040, net_zero_scope="operations"), 1),
    (F(climate_ambition="towards net zero"), 1),
    (F(interim_target="none"), 0),
    (F(), None),
])
def test_c2(facts, expected):
    assert c2_targets(facts) == expected


@pytest.mark.parametrize("pct,expected", [
    (50, 3), (49.9, 2), (25, 2), (24.9, 1), (0, 1), (-0.1, 0),
])
def test_c3_thresholds(pct, expected):
    assert c3_progress(F(progress_pct=pct)) == expected


def test_c3_nd():
    assert c3_progress(F(progress_basis="base year reset")) is None


@pytest.mark.parametrize("pct,expected", [
    (90, 3), (89.9, 2), (50, 2), (49.9, 1), (0.1, 1), (0, 0),
])
def test_c4_thresholds(pct, expected):
    assert c4_renewables(F(renewable_share_pct=pct)) == expected


def test_c4_nd():
    assert c4_renewables(F()) is None


@pytest.mark.parametrize("facts,expected", [
    (F(lever_ppa="yes", lever_onsite="yes", lever_efficiency="yes"), 3),
    (F(lever_ppa="yes", lever_efficiency="yes"), 2),
    (F(lever_onsite="yes"), 1),
    (F(), None),  # never 0: absence of evidence is n/d
])
def test_c5(facts, expected):
    assert c5_levers(facts) == expected


def test_nd_is_left_out_of_maturity_index():
    s = score_company("X", F(scope12_t=1, scope3_coverage="full", renewable_share_pct=95))
    assert s.criteria == {"C1": 3, "C2": None, "C3": None, "C4": 3, "C5": None}
    assert s.maturity_index == 100
    assert s.coverage == 2
    assert s.low_confidence


# Hand recalculation, see the worked examples in rubric/MATURITY_RUBRIC.md.
HAND = {
    "Henkel": ({"C1": 3, "C2": 3, "C3": 2, "C4": 3, "C5": 3}, 93, 7.0),
    "DHL Group": ({"C1": 3, "C2": 3, "C3": 1, "C4": 3, "C5": 1}, 73, 10.0),
}


@pytest.mark.parametrize("company", sorted(HAND))
def test_hand_recalculation_matches(company):
    by = facts_by_company(load_sources())
    s = score_company(company, by[company])
    crit, mi, prio = HAND[company]
    assert s.criteria == crit
    assert s.maturity_index == mi
    assert s.priority() == prio
