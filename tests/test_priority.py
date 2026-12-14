"""Ranking rules and how sensitive the top 5 is to the n/d assumption."""
from prioritise import eligible, rank, score_all, top, watch_list


def test_top5_requires_coverage():
    scores = score_all()
    names = top(scores)
    assert len(names) == 5
    by = {s.company: s for s in scores}
    assert all(eligible(by[n]) for n in names)


def test_top5_current_result():
    assert top(score_all()) == ["DHL Group", "Kuehne+Nagel", "Nestle", "Novartis", "Roche"]


def test_low_coverage_goes_to_watch_list():
    assert watch_list(score_all()) == ["Schaeffler"]


def test_sensitivity_to_nd_assumption():
    """Four of five names stay in the top 5 whether n/d counts as 0, 1.5 or 3."""
    base = set(top(score_all()))
    for gap in (0.0, 3.0):
        assert len(base & set(top(score_all(), nd_gap=gap))) >= 4


def test_ranking_is_deterministic():
    a = [s.company for s in rank(score_all())]
    b = [s.company for s in rank(score_all())]
    assert a == b


def test_every_top5_and_watch_company_has_an_angle_backed_by_its_own_facts():
    from facts import load_sources
    from prioritise import load_angles
    facts = {r["fact_id"]: r["company"] for r in load_sources()}
    angles = load_angles()
    scores = score_all()
    for name in top(scores) + watch_list(scores):
        a = angles[name]
        ids = a["fact_ids"].split(";")
        assert ids and all(facts.get(i) == name for i in ids), name
        assert a["conversation"] and a["stakeholder_role"]


def test_briefs_cite_only_existing_facts_of_their_company():
    import re
    from facts import ROOT, load_sources
    facts = {r["fact_id"]: r["company"] for r in load_sources()}
    expected = {"01_DHL_Group.md": "DHL Group", "02_Nestle.md": "Nestle", "03_Novartis.md": "Novartis"}
    for fname, company in expected.items():
        text = (ROOT / "briefs" / fname).read_text()
        ids = re.findall(r"F\d{3}", text)
        assert ids, fname
        assert all(facts[i] == company for i in ids), fname
        assert "Fictional scenario" in text
        assert company in top(score_all())
