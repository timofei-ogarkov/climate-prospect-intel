"""Data discipline: every fact is sourced, dated and in the universe."""
from check_sources import problems
from facts import ND, facts_by_company, load_sources, load_universe, value


def test_sources_file_is_clean():
    assert problems(load_sources(), load_universe()) == []


def test_universe_has_12_to_15_companies():
    assert 12 <= len(load_universe()) <= 15


def test_every_company_has_profile_and_targets():
    by = facts_by_company(load_sources())
    for u in load_universe():
        f = by[u["company"]]
        assert value(f, "hq") != ND, u["company"]
        assert value(f, "size") != ND, u["company"]


def test_broken_rows_are_caught():
    rows = load_sources()[:2]
    bad = dict(rows[0], source_url="", accessed_date="14.12.2026")
    bad2 = dict(rows[1], field="sbti_status", value="maybe")
    errs = problems([bad, bad2], load_universe())
    assert any("source_url" in e for e in errs)
    assert any("accessed_date" in e for e in errs)
    assert any("maybe" in e for e in errs)


def test_unknown_company_is_caught():
    row = dict(load_sources()[0], company="Not In Universe AG")
    assert any("not in universe" in e for e in problems([row], load_universe()))
