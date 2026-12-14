"""Build deck/Prospect_Intel_Brief.pptx (5 slides) from the scored data.

    python src/build_deck.py
"""
from __future__ import annotations

from pptx import Presentation
from pptx.chart.data import XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

from facts import ROOT, facts_by_company, load_sources, load_universe, number
from prioritise import load_angles, rank, score_all, top, watch_list

OUT = ROOT / "deck" / "Prospect_Intel_Brief.pptx"

DARK = RGBColor(0x17, 0x3B, 0x34)     # deep forest
MID = RGBColor(0x2F, 0x6B, 0x55)
SOFT = RGBColor(0xE6, 0xF0, 0xEB)
AMBER = RGBColor(0xD9, 0x8E, 0x04)
GREY = RGBColor(0x5F, 0x66, 0x6B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1E, 0x24, 0x28)
SECTOR_COLORS = {
    "Automotive": RGBColor(0x5F, 0x66, 0x6B),
    "Pharma": RGBColor(0x2F, 0x6B, 0x55),
    "FMCG": RGBColor(0x7B, 0x5E, 0xA7),
    "Logistics": RGBColor(0xD9, 0x8E, 0x04),
}
HEAD_FONT, BODY_FONT = "Cambria", "Calibri"
W, H = Inches(13.333), Inches(7.5)
MARGIN = Inches(0.6)


def sector_group(sector: str) -> str:
    for key in ("Automotive", "Pharma", "FMCG", "Logistics"):
        if key in sector:
            return key
    return "Other"


def text(slide, x, y, w, h, runs, size=14, color=INK, font=BODY_FONT, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name=None):
    """runs: str, or list of paragraphs; a paragraph is str or list of (text, opts)."""
    box = slide.shapes.add_textbox(x, y, w, h)
    if name:
        box.name = name
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    paras = [runs] if isinstance(runs, str) else runs
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(6)
        parts = [(para, {})] if isinstance(para, str) else para
        for t, opts in parts:
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = opts.get("font", font)
            f.size = Pt(opts.get("size", size))
            f.bold = opts.get("bold", bold)
            f.italic = opts.get("italic", False)
            f.color.rgb = opts.get("color", color)
    return box


def title(slide, t, sub=None):
    text(slide, MARGIN, Inches(0.45), W - 2 * MARGIN, Inches(0.8), t, size=34,
         font=HEAD_FONT, bold=True, color=DARK, name="Title")
    if sub:
        text(slide, MARGIN, Inches(1.25), W - 2 * MARGIN, Inches(0.5), sub, size=16, color=GREY,
             name="Subtitle")


def footer(slide, src):
    text(slide, MARGIN, Inches(6.95), W - 2 * MARGIN, Inches(0.35), src, size=10, color=GREY,
         name="Footer")


def card(slide, x, y, w, h, fill=SOFT):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    s.adjustments[0] = 0.06
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.fill.background()
    s.shadow.inherit = False
    return s


def circle_num(slide, x, y, n, fill=MID):
    d = Inches(0.55)
    c = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, y, d, d)
    c.fill.solid()
    c.fill.fore_color.rgb = fill
    c.line.fill.background()
    c.shadow.inherit = False
    tf = c.text_frame
    tf.margin_left = tf.margin_right = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = str(n)
    r.font.size, r.font.bold, r.font.name = Pt(18), True, BODY_FONT
    r.font.color.rgb = WHITE
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE


def slide_method(prs, n_facts, n_comp, n_nd):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "How the prospect list was built",
          "Public disclosures only, every fact sourced, one rubric applied to all")
    stats = [(str(n_comp), "large C&I companies\nautomotive, pharma, FMCG, logistics"),
             (str(n_facts), "facts, each with URL, year\nand access date in SOURCES.csv"),
             (str(n_nd), "criterion scores marked n/d\n(unknown is not zero)")]
    for i, (big, small) in enumerate(stats):
        x = MARGIN + i * Inches(4.15)
        card(s, x, Inches(2.0), Inches(3.85), Inches(1.9))
        text(s, x + Inches(0.3), Inches(2.15), Inches(3.3), Inches(0.9), big, size=54,
             font=HEAD_FONT, bold=True, color=DARK)
        text(s, x + Inches(0.3), Inches(3.05), Inches(3.3), Inches(0.8), small.split("\n"),
             size=14, color=GREY)
    steps = [("Collect", "Annual / sustainability reports, ESRS E1 pages, company target statements"),
             ("Score", "5 criteria x 0-3: disclosure, targets, progress, renewables, levers"),
             ("Rank", "Priority = commitment x 2 + delivery gaps; call list needs 4/5 scored")]
    for i, (h, b) in enumerate(steps):
        x = MARGIN + i * Inches(4.15)
        circle_num(s, x, Inches(4.45), i + 1)
        text(s, x + Inches(0.75), Inches(4.45), Inches(3.2), Inches(0.5), h, size=20, bold=True,
             color=DARK, anchor=MSO_ANCHOR.MIDDLE)
        text(s, x + Inches(0.75), Inches(5.0), Inches(3.2), Inches(1.2), b, size=14, color=INK)
    footer(s, "Rubric: rubric/MATURITY_RUBRIC.md. Sources accessed 2026-12-14. "
              "Research exercise; not affiliated with any company shown.")
    s.notes_slide.notes_text_frame.text = (
        "Facts come only from the companies' own public reports and web pages, plus Wikipedia for "
        "HQ and size. Scores are computed by code from the facts, so anyone re-applying the rubric "
        "gets the same numbers.")


def slide_map(prs, scores, universe):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "Market map: reporting maturity vs. call priority",
          "Top right = reports well and still has a gap to close")
    sector = {u["company"]: sector_group(u["sector"]) for u in universe}
    pts = sorted((sc for sc in scores if sc.maturity_index is not None),
                 key=lambda sc: (sc.maturity_index, sc.priority(), sc.company))
    # one series, coloured per point (multi-series scatter renders unreliably outside PowerPoint)
    data = XyChartData()
    ser = data.add_series("Companies")
    for sc in pts:
        ser.add_data_point(sc.maturity_index, sc.priority())
    gf = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER, MARGIN, Inches(1.85),
                            Inches(8.6), Inches(4.75), data)
    ch = gf.chart
    ch.has_legend = False
    xa, ya = ch.category_axis, ch.value_axis
    xa.minimum_scale, xa.maximum_scale, xa.major_unit = 50, 100, 10
    ya.minimum_scale, ya.maximum_scale, ya.major_unit = 2, 11, 1
    for ax, label in ((xa, "Maturity index (0-100)"), (ya, "Priority score")):
        ax.has_title = True
        ax.axis_title.text_frame.text = label
        tr = ax.axis_title.text_frame.paragraphs[0].runs[0]
        tr.font.size, tr.font.bold, tr.font.name = Pt(12), False, BODY_FONT
        tr.font.color.rgb = GREY
        ax.tick_labels.font.size = Pt(11)
        ax.tick_labels.font.color.rgb = GREY
        ax.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
    ya.has_major_gridlines = True
    ya.major_gridlines.format.line.color.rgb = RGBColor(0xE3, 0xE3, 0xE3)
    xa.has_major_gridlines = False
    callers = set(top(scores))
    plot_ser = ch.plots[0].series[0]
    plot_ser.format.line.fill.background()
    plot_ser.marker.style = XL_MARKER_STYLE.CIRCLE
    plot_ser.marker.size = 11
    seen: dict[tuple, int] = {}
    for i, sc in enumerate(pts):
        pt = plot_ser.points[i]
        pt.marker.style = XL_MARKER_STYLE.CIRCLE
        pt.marker.size = 11
        pt.marker.format.fill.solid()
        pt.marker.format.fill.fore_color.rgb = SECTOR_COLORS[sector[sc.company]]
        pt.marker.format.line.color.rgb = WHITE
        key = (sc.maturity_index, sc.priority())
        tied = [o.company for o in pts if (o.maturity_index, o.priority()) == key]
        lab = pt.data_label
        crowded_right = any(0 < o.maturity_index - sc.maturity_index <= 8
                            and abs(o.priority() - sc.priority()) < 0.3 for o in pts)
        lab.position = XL_LABEL_POSITION.LEFT if crowded_right else XL_LABEL_POSITION.RIGHT
        tf = lab.text_frame
        # tied points share one label, written on the first of them
        tf.text = " / ".join(n.replace(" Group", "") for n in tied) if key not in seen else " "
        seen.setdefault(key, i)
        r = tf.paragraphs[0].runs[0]
        r.font.size = Pt(10)
        r.font.name = BODY_FONT
        r.font.bold = any(n in callers for n in tied)
        r.font.color.rgb = INK if r.font.bold else GREY
    # sector legend, drawn as shapes
    lx = MARGIN + Inches(1.0)
    for grp, col in SECTOR_COLORS.items():
        dot = s.shapes.add_shape(MSO_SHAPE.OVAL, lx, Inches(6.62), Inches(0.16), Inches(0.16))
        dot.fill.solid()
        dot.fill.fore_color.rgb = col
        dot.line.fill.background()
        dot.shadow.inherit = False
        text(s, lx + Inches(0.22), Inches(6.56), Inches(1.4), Inches(0.3), grp, size=12, color=INK)
        lx += Inches(1.6)
    x = MARGIN + Inches(8.9)
    card(s, x, Inches(1.95), Inches(3.25), Inches(4.0))
    text(s, x + Inches(0.25), Inches(2.1), Inches(2.8), Inches(4.5), [
        [("Reading the map", {"bold": True, "size": 16, "color": DARK})],
        "Bold labels are the 5 companies on the call list.",
        "Most companies already buy over 90% renewable electricity. The open gap is "
        "fuel and heat (Scope 1), not power.",
        "Henkel and Beiersdorf score high on maturity but have less left to deliver, "
        "so priority is lower.",
        "Tied scores share one point and one label.",
    ], size=13)
    footer(s, "Maturity index and priority: Tracker sheet of tracker/Prospect_Tracker.xlsx "
              "(rubric/MATURITY_RUBRIC.md).")


def slide_top5(prs, scores, angles):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "Top 5 prospects and the conversation to open",
          "Validated targets, measured baselines, and a delivery gap that is still open")
    names = top(scores)
    by = {sc.company: sc for sc in scores}
    rows, cols = len(names) + 1, 5
    tbl = s.shapes.add_table(rows, cols, MARGIN, Inches(1.9), W - 2 * MARGIN, Inches(4.6)).table
    widths = [Inches(1.9), Inches(1.0), Inches(3.6), Inches(3.4), Inches(2.233)]
    for i, w in enumerate(widths):
        tbl.columns[i].width = w
    head = ["Company", "Priority", "Why now (from their reports)", "Conversation", "Likely stakeholder"]
    for c, h in enumerate(head):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = DARK
        cell.text = h
        r = cell.text_frame.paragraphs[0].runs[0]
        r.font.size, r.font.bold, r.font.name = Pt(13), True, BODY_FONT
        r.font.color.rgb = WHITE
    for i, n in enumerate(names, 1):
        a = angles[n]
        conv = a["conversation"].split(":")[0]
        role = a["stakeholder_role"].split(";")[0]
        vals = [f"{i}. {n}", f"{by[n].priority():.1f}", a["headline"], conv, role]
        for c, v in enumerate(vals):
            cell = tbl.cell(i, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = SOFT if i % 2 else WHITE
            cell.text = v
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            r = cell.text_frame.paragraphs[0].runs[0]
            r.font.size, r.font.name = Pt(12), BODY_FONT
            r.font.bold = c == 0
            r.font.color.rgb = INK
    wl = ", ".join(watch_list(scores))
    footer(s, f"Watch list (research first, too many n/d): {wl}. Evidence per row: "
              "data/angles.csv fact_ids -> sources/SOURCES.csv.")


def slide_case(prs, by_facts):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    f = by_facts["DHL Group"]
    title(s, "Case: DHL Group, where the remaining gap sits",
          "Electricity is nearly done; fuels and heat decide the 2030 Scope 1+2 target")
    prog, re_ = number(f, "progress_pct"), number(f, "renewable_share_pct")
    s1, s12 = number(f, "scope1_t"), number(f, "scope12_t")
    stats = [(f"-{prog:.1f}%", "Scope 1+2 vs 2021 (2025)"),
             ("-42%", "SBTi-verified Scope 1+2 target for 2030"),
             (f"{re_:.1f}%", "renewable share of electricity (2025)"),
             (f"{s1 / 1e6:.2f} Mt", f"of {s12 / 1e6:.2f} Mt Scope 1+2 is Scope 1 (fuels, heat)")]
    for i, (big, small) in enumerate(stats):
        y = Inches(1.95) + i * Inches(1.18)
        card(s, MARGIN, y, Inches(5.2), Inches(1.05), fill=SOFT if i != 1 else RGBColor(0xFB, 0xEF, 0xD5))
        text(s, MARGIN + Inches(0.25), y, Inches(2.6), Inches(1.05), big, size=30, font=HEAD_FONT,
             bold=True, color=AMBER if i == 1 else DARK, anchor=MSO_ANCHOR.MIDDLE)
        text(s, MARGIN + Inches(2.85), y, Inches(2.2), Inches(1.05), small, size=13, color=INK,
             anchor=MSO_ANCHOR.MIDDLE)
    x = MARGIN + Inches(5.7)
    text(s, x, Inches(1.95), Inches(6.4), Inches(4.8), [
        [("Discovery questions", {"bold": True, "size": 18, "color": DARK})],
        "1. How much of the remaining Scope 1+2 reduction to 2030 comes from the fleet, "
        "and how much from hubs and depots?",
        "2. When a site electrifies (charging, heat pumps), what binds first: grid "
        "connection, load management or capex approval?",
        "3. How is site energy data collected today, and who uses it to choose projects?",
        [("Possible next step", {"bold": True, "size": 18, "color": DARK})],
        "Map 3-5 hubs in one country by electrification readiness, then pick one for a "
        "site assessment. No savings figures before site data exist.",
        [("Stakeholders (roles): ", {"bold": True}),
         ("Head of Group Sustainability; Head of Real Estate & Facilities", {})],
    ], size=15)
    footer(s, "Facts F174, F176, F182-F184, F186 from DHL Group 2025 Annual Report, ESRS E1 "
              "(reporting-hub.group.dhl.com), accessed 2026-12-14. Full brief: briefs/01_DHL_Group.md")


def slide_next(prs, scores):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "Next steps", "Close the data gaps before the calls, then start with the top 5")
    nd = [sc.company for sc in scores if sc.nd_count >= 2]
    items = [
        ("Fill the n/d gaps", "Read the full ESRS E1 tables for " + ", ".join(nd) +
         " (absolute emissions, progress, levers) and re-run the scoring."),
        ("Verify targets at the source", "Check each SBTi status on the SBTi target dashboard; "
         "today it follows the company's own statement."),
        ("Start outreach", "Use the three briefs (DHL Group, Nestle, Novartis) for discovery "
         "calls; no savings figures before site data."),
        ("Refresh yearly", "New reports arrive in March-April: update SOURCES.csv, rebuild the "
         "tracker, compare rank changes."),
    ]
    for i, (h, b) in enumerate(items):
        col, row = i % 2, i // 2
        x = MARGIN + col * Inches(6.15)
        y = Inches(2.0) + row * Inches(2.3)
        card(s, x, y, Inches(5.9), Inches(2.0))
        circle_num(s, x + Inches(0.3), y + Inches(0.3), i + 1, fill=AMBER if i == 0 else MID)
        text(s, x + Inches(1.05), y + Inches(0.3), Inches(4.6), Inches(0.55), h, size=20,
             bold=True, color=DARK, anchor=MSO_ANCHOR.MIDDLE)
        text(s, x + Inches(1.05), y + Inches(0.9), Inches(4.6), Inches(1.0), b, size=14)
    footer(s, "Rebuild: python src/check_sources.py && python src/build_tracker.py && "
              "python src/build_deck.py")


def build(out=OUT):
    rows, universe = load_sources(), load_universe()
    scores = score_all(rows, universe)
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    n_nd = sum(sc.nd_count for sc in scores)
    slide_method(prs, len(rows), len(universe), n_nd)
    slide_map(prs, rank(scores), universe)
    slide_top5(prs, scores, load_angles())
    slide_case(prs, facts_by_company(rows))
    slide_next(prs, scores)
    prs.core_properties.title = "Prospect Intel Brief"
    prs.core_properties.author = "climate-prospect-intel"
    out.parent.mkdir(exist_ok=True)
    prs.save(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    build()
