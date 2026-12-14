"""The workbook shows only sourced facts, and its formulas agree with Python."""
import os

import pytest
from openpyxl import load_workbook

from build_tracker import FACT_COLUMNS, build
from facts import ND, facts_by_company, load_sources, load_universe
from prioritise import score_all
from recalc import recalculated, soffice, tracker_values


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("x") / "Prospect_Tracker.xlsx"
    build(out)
    return out


def test_sheets(built):
    wb = load_workbook(built)
    assert wb.sheetnames == ["About", "Tracker", "Top5", "Rubric", "Sources"]


def test_every_fact_cell_is_sourced_or_nd(built):
    ws = load_workbook(built)["Tracker"]
    hdr = [c.value for c in ws[1]]
    ids = {r["fact_id"] for r in load_sources()}
    by = facts_by_company(load_sources())
    filled = nd = 0
    for row in ws.iter_rows(min_row=2):
        company = row[0].value
        for head, field, _ in FACT_COLUMNS:
            cell = row[hdr.index(head)]
            if cell.value == ND:
                assert field not in by[company]
                nd += 1
            else:
                assert cell.comment is not None, (company, head)
                fid = cell.comment.text.split(":")[0]
                assert fid in ids and by[company][field]["fact_id"] == fid
                filled += 1
    assert filled == len(load_sources())  # every fact appears exactly once
    assert filled + nd == len(load_universe()) * len(FACT_COLUMNS)


def test_derived_columns_are_formulas(built):
    ws = load_workbook(built)["Tracker"]
    hdr = [c.value for c in ws[1]]
    for head in ("Maturity index (0-100)", "Coverage (of 5)", "Priority score"):
        col = hdr.index(head)
        for row in ws.iter_rows(min_row=2):
            assert str(row[col].value).startswith("="), head


@pytest.mark.skipif(soffice() is None and not os.environ.get("REQUIRE_LIBREOFFICE"),
                    reason="LibreOffice not installed")
def test_recalculated_formulas_match_python(built):
    values = tracker_values(recalculated(built))
    for s in score_all():
        v = values[s.company]
        assert v["Maturity index (0-100)"] == s.maturity_index
        assert v["Coverage (of 5)"] == s.coverage
        assert v["Priority score"] == pytest.approx(s.priority())
