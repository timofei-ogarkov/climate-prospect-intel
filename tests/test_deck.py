"""The deck has the five slides the spec asks for, in order, and its numbers
come from the scored data."""
import pytest
from pptx import Presentation

from build_deck import build
from prioritise import score_all, top


@pytest.fixture(scope="module")
def deck(tmp_path_factory):
    out = tmp_path_factory.mktemp("d") / "deck.pptx"
    build(out)
    return Presentation(out)


def slide_text(slide):
    parts = []
    for sh in slide.shapes:
        if sh.has_text_frame:
            parts.append(sh.text_frame.text)
        if sh.has_table:
            parts += [c.text for r in sh.table.rows for c in r.cells]
    return "\n".join(parts)


def test_five_slides_in_spec_order(deck):
    titles = [slide_text(s).split("\n")[0] for s in deck.slides]
    assert len(titles) == 5
    for title, word in zip(titles, ["How the prospect list", "Market map", "Top 5", "Case", "Next steps"]):
        assert title.startswith(word)


def test_top5_slide_lists_the_ranked_companies(deck):
    text = slide_text(deck.slides[2])
    for i, name in enumerate(top(score_all()), 1):
        assert f"{i}. {name}" in text


def test_map_has_one_point_per_scored_company(deck):
    chart = next(sh.chart for sh in deck.slides[1].shapes if sh.has_chart)
    xs = list(chart.plots[0].series[0].values)
    assert len(xs) == sum(1 for s in score_all() if s.maturity_index is not None)


def test_no_savings_language(deck):
    text = " ".join(slide_text(s) for s in deck.slides).lower()
    for phrase in ("will save", "savings of", "payback", "we worked with", "our client"):
        assert phrase not in text
