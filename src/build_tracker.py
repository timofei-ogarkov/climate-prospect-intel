"""Build tracker/Prospect_Tracker.xlsx from SOURCES.csv.

Every fact cell carries a comment with its fact_id; cells without a fact
show "n/d". Rubric scores are written as values (computed by scoring.py);
maturity index, coverage and priority are Excel formulas over those scores,
so changing a score in the sheet updates them.

    python src/build_tracker.py
"""
from __future__ import annotations

import csv
from datetime import datetime

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

from facts import ND, ROOT, SOURCE_COLUMNS, facts_by_company, load_sources, load_universe
from prioritise import eligible, load_angles, rank, score_all, top, watch_list
from scoring import CRITERIA, CRITERIA_NAMES

OUT = ROOT / "tracker" / "Prospect_Tracker.xlsx"
FONT = "Arial"
HEAD = PatternFill("solid", fgColor="1F4E5A")
ND_FILL = PatternFill("solid", fgColor="EFEFEF")
SCORE_FILL = PatternFill("solid", fgColor="E8F3EE")
THIN = Side(style="thin", color="C8C8C8")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
FIXED_TIME = datetime(2026, 12, 14)  # fixed document dates, so rebuilds differ only in zip metadata

# (header, field, kind) ; kind: text | t (tonnes) | pct | yes
FACT_COLUMNS = [
    ("HQ", "hq", "text"),
    ("Size", "size", "text"),
    ("Scope 1 (tCO2e)", "scope1_t", "t"),
    ("Scope 2 market-based (tCO2e)", "scope2_mb_t", "t"),
    ("Scope 1+2 (tCO2e)", "scope12_t", "t"),
    ("Scope 3 (tCO2e)", "scope3_t", "t"),
    ("Scope 3 coverage", "scope3_coverage", "text"),
    ("GHG data year", "ghg_data_year", "text"),
    ("Net-zero year", "net_zero_target", "text"),
    ("Net-zero scope", "net_zero_scope", "text"),
    ("Interim targets", "interim_target", "text"),
    ("Other ambition", "climate_ambition", "text"),
    ("SBTi", "sbti_status", "text"),
    ("Progress vs base (% reduction)", "progress_pct", "pct"),
    ("Progress basis", "progress_basis", "text"),
    ("Renewable electricity (%)", "renewable_share_pct", "pct"),
    ("PPA", "lever_ppa", "yes"),
    ("On-site renewables", "lever_onsite", "yes"),
    ("Efficiency programme", "lever_efficiency", "yes"),
    ("Disclosure note", "disclosure_note", "text"),
]
GAP_LABELS = {
    "scope12_t": "Scope 1+2 value", "scope3_coverage": "Scope 3",
    "net_zero_target": "net-zero year", "sbti_status": "SBTi status",
    "progress_pct": "progress vs base", "renewable_share_pct": "renewable share",
    "lever_ppa": "PPA", "lever_onsite": "on-site generation", "lever_efficiency": "efficiency programme",
}


def gaps(f) -> str:
    """What the company's reporting does not show (from the sources reviewed)."""
    out = []
    for field, label in GAP_LABELS.items():
        if field == "scope12_t":
            if field not in f and not ("scope1_t" in f and "scope2_mb_t" in f):
                out.append(label)
        elif field not in f:
            out.append(label)
    if f.get("scope3_coverage", {}).get("value") == "partial":
        out.append("Scope 3 only partial")
    if "scope1_t" not in f and "scope12_t" in f:
        out.append("Scope 1/2 split")
    return "; ".join(out) if out else "none found"


def style_header(ws, row: int, ncols: int) -> None:
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = Font(name=FONT, bold=True, color="FFFFFF")
        cell.fill = HEAD
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = BOX


def body_font(ws) -> None:
    for row in ws.iter_rows():
        for cell in row:
            if cell.font is None or cell.font.name != FONT:
                cell.font = Font(name=FONT, size=10, bold=cell.font.bold if cell.font else False,
                                 color=cell.font.color if cell.font else None)


def sheet_about(wb, n_facts: int, n_companies: int) -> None:
    ws = wb.active
    ws.title = "About"
    lines = [
        ("Climate Prospect Tracker", True),
        ("Research exercise built from public sustainability disclosures. Not affiliated with any of the companies.", False),
        ("", False),
        (f"{n_companies} companies, {n_facts} sourced facts. Every fact cell has a comment with its fact_id; the row in 'Sources' gives URL, publication year and access date.", False),
        ("n/d = not determined: no evidence located in the sources reviewed. n/d is NOT a zero score.", False),
        ("Scores C1-C5 (0-3) follow rubric/MATURITY_RUBRIC.md and are computed by src/scoring.py.", False),
        ("Maturity index, coverage and priority are formulas over C1-C5 on the 'Tracker' sheet.", False),
        ("Grey cells = n/d. Green cells = rubric scores (inputs to the formulas).", False),
        ("Figures are as the companies report them; 'calculated' in a claim means a simple sum or % from two reported figures.", False),
        ("No figures are estimated, and no savings are claimed anywhere in this workbook.", False),
        ("", False),
        ("Sheets: Tracker (one row per company) - Top5 (call list and watch list) - Rubric - Sources", False),
    ]
    for i, (text, bold) in enumerate(lines, 1):
        c = ws.cell(row=i, column=1, value=text)
        c.font = Font(name=FONT, size=14 if i == 1 else 10, bold=bold)
    ws.column_dimensions["A"].width = 130


def sheet_tracker(wb, universe, by, scores) -> dict[str, int]:
    ws = wb.create_sheet("Tracker")
    headers = (["Company", "Country", "Sector", "Region"] + [h for h, _, _ in FACT_COLUMNS]
               + ["Gaps (not found in sources)"]
               + [f"{c} {CRITERIA_NAMES[c]}" for c in CRITERIA]
               + ["Maturity index (0-100)", "Coverage (of 5)", "Priority score", "Call list"])
    ws.append(headers)
    style_header(ws, 1, len(headers))
    ws.row_dimensions[1].height = 45
    first_score_col = 4 + len(FACT_COLUMNS) + 2
    sc = [get_column_letter(first_score_col + i) for i in range(5)]
    row_of = {}
    by_score = {s.company: s for s in scores}
    call = set(top(scores))
    for r, u in enumerate(universe, start=2):
        name = u["company"]
        f = by.get(name, {})
        row_of[name] = r
        ws.cell(row=r, column=1, value=name).font = Font(name=FONT, bold=True, size=10)
        for c, key in enumerate(("country", "sector", "region"), start=2):
            ws.cell(row=r, column=c, value=u[key])
        for i, (_, field, kind) in enumerate(FACT_COLUMNS):
            cell = ws.cell(row=r, column=5 + i)
            fact = f.get(field)
            if fact is None:
                cell.value = ND
                cell.fill = ND_FILL
                cell.alignment = Alignment(horizontal="center")
                continue
            v = fact["value"]
            if kind == "t":
                cell.value = float(v)
                cell.number_format = "#,##0"
            elif kind == "pct":
                cell.value = float(v) / 100
                cell.number_format = "0.0%"
            else:
                cell.value = v
            cell.comment = Comment(f"{fact['fact_id']}: {fact['claim']}", "tracker")
        ws.cell(row=r, column=5 + len(FACT_COLUMNS), value=gaps(f))
        s = by_score[name]
        for i, c in enumerate(CRITERIA):
            cell = ws.cell(row=r, column=first_score_col + i)
            v = s.criteria[c]
            cell.value = ND if v is None else v
            cell.fill = ND_FILL if v is None else SCORE_FILL
            cell.alignment = Alignment(horizontal="center")
        rng = f"{sc[0]}{r}:{sc[4]}{r}"
        mi, cov, pr, cl = (get_column_letter(first_score_col + 5 + k) for k in range(4))
        ws[f"{mi}{r}"] = f'=IF(COUNT({rng})=0,"n/d",ROUND(100*SUM({rng})/(3*COUNT({rng})),0))'
        ws[f"{cov}{r}"] = f"=COUNT({rng})"
        gap = lambda col: f"IF(ISNUMBER({col}{r}),3-{col}{r},1.5)"
        ws[f"{pr}{r}"] = f"=2*IF(ISNUMBER({sc[1]}{r}),{sc[1]}{r},0)+{gap(sc[2])}+{gap(sc[3])}+{gap(sc[4])}"
        ws[f"{pr}{r}"].number_format = "0.0"
        ws[f"{cl}{r}"] = ("Top 5" if name in call else
                          "Research first" if not eligible(s) else "")
    widths = [18, 12, 20, 8] + [14] * len(FACT_COLUMNS) + [40] + [11] * 5 + [12, 10, 10, 13]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for col in ("interim_target", "disclosure_note", "size", "progress_basis"):
        idx = 5 + [fc[1] for fc in FACT_COLUMNS].index(col)
        ws.column_dimensions[get_column_letter(idx)].width = 34
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.border = BOX
            cell.alignment = Alignment(wrap_text=True, vertical="top",
                                       horizontal=cell.alignment.horizontal)
    ws.freeze_panes = "B2"
    tab = Table(displayName="Tracker", ref=f"A1:{get_column_letter(len(headers))}{len(universe) + 1}")
    tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=False)
    ws.add_table(tab)
    return row_of


def sheet_top5(wb, scores, angles) -> None:
    ws = wb.create_sheet("Top5")
    headers = ["Rank", "Company", "Priority", "Maturity index", "Coverage", "Why now",
               "Conversation to open", "Likely stakeholder (role)", "Evidence (fact_ids)"]
    ws.append(["Call list: committed, measured, not yet delivered"])
    ws["A1"].font = Font(name=FONT, size=13, bold=True)
    ws.append(headers)
    style_header(ws, 2, len(headers))
    ranked = {s.company: s for s in rank(scores)}
    for i, name in enumerate(top(scores), 1):
        s, a = ranked[name], angles[name]
        ws.append([i, name, s.priority(), s.maturity_index, f"{s.coverage}/5",
                   a["why_now"], a["conversation"], a["stakeholder_role"], a["fact_ids"]])
    ws.append([])
    ws.append(["Watch list: high priority on paper, but too many n/d to call yet"])
    ws.cell(row=ws.max_row, column=1).font = Font(name=FONT, size=13, bold=True)
    ws.append(headers)
    style_header(ws, ws.max_row, len(headers))
    for name in watch_list(scores):
        s, a = ranked[name], angles[name]
        ws.append(["-", name, s.priority(), s.maturity_index, f"{s.coverage}/5",
                   a["why_now"], a["conversation"], a["stakeholder_role"], a["fact_ids"]])
    for i, w in enumerate([6, 16, 9, 10, 9, 60, 42, 40, 22], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=3):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if cell.column == 3 and isinstance(cell.value, float):
                cell.number_format = "0.0"


def sheet_rubric(wb) -> None:
    ws = wb.create_sheet("Rubric")
    rows = [
        ["Criterion", "3", "2", "1", "0", "n/d"],
        ["C1 GHG disclosure", "Scope 1+2 value and full Scope 3", "Scope 1+2 and partial Scope 3",
         "Scope 1+2 only", "States no GHG inventory", "No Scope 1+2 value located"],
        ["C2 Targets & validation", "Value-chain net-zero year AND SBTi-validated near-term target",
         "One of the two", "Other target or ambition only", "States no target", "No target info located"],
        ["C3 Progress vs baseline", ">= 50% reduction", "25% to < 50%", "0% to < 25%", "Above baseline",
         "No figure, or base year just reset"],
        ["C4 Renewable electricity", ">= 90%", "50% to < 90%", "> 0% to < 50%", "0%", "No share located"],
        ["C5 Levers in place", "PPA + on-site + efficiency", "Two of three", "One of three", "(not used)",
         "None located"],
        [],
        ["Maturity index = 100 * sum of scored criteria / (3 * number scored); n/d left out."],
        ["Priority = 2*C2 + (3-C3) + (3-C4) + (3-C5); n/d counts as 1.5 in a gap term."],
        ["Call list = top 5 by priority among companies with at least 4 of 5 criteria scored."],
        ["Full text: rubric/MATURITY_RUBRIC.md"],
    ]
    for r in rows:
        ws.append(r)
    style_header(ws, 1, 6)
    for i, w in enumerate([24, 38, 30, 26, 22, 30], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")


def sheet_sources(wb, rows) -> None:
    ws = wb.create_sheet("Sources")
    ws.append(SOURCE_COLUMNS)
    style_header(ws, 1, len(SOURCE_COLUMNS))
    for r in rows:
        ws.append([r[c] for c in SOURCE_COLUMNS])
    for i, w in enumerate([8, 16, 18, 26, 60, 50, 10, 12], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    tab = Table(displayName="Sources", ref=f"A1:H{len(rows) + 1}")
    tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
    ws.add_table(tab)


def build(out=OUT) -> None:
    rows, universe = load_sources(), load_universe()
    by = facts_by_company(rows)
    scores = score_all(rows, universe)
    wb = Workbook()
    sheet_about(wb, len(rows), len(universe))
    sheet_tracker(wb, universe, by, scores)
    sheet_top5(wb, scores, load_angles())
    sheet_rubric(wb)
    sheet_sources(wb, rows)
    for ws in wb.worksheets:
        body_font(ws)
    wb.properties.creator = "climate-prospect-intel"
    wb.properties.created = FIXED_TIME
    wb.properties.modified = FIXED_TIME
    out.parent.mkdir(exist_ok=True)
    wb.save(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    build()
