# climate-prospect-intel

Research exercise: a maturity-scored prospect database of 14 large C&I
companies (automotive, pharma, FMCG, logistics; DACH with two CEE companies),
built only from their public sustainability disclosures. Every fact has a
source row. A reproducible rubric scores each company, a priority score ranks
them, and the results feed an Excel tracker, three outreach briefs and a
5-slide deck.

> **Research exercise.** Not affiliated with, commissioned by or in contact
> with any company named here. Figures are as the companies publish them; no
> emissions figure is estimated, and no savings are promised anywhere.
> Stakeholders are roles, never people. The contact scenarios in the briefs
> are fictional.

## Problem

A sales team selling energy efficiency, decarbonisation advice or PPAs to
large industrial companies needs to know who to call first and what to say.
The answer sits in long sustainability reports, and every company reports
differently. Lists built by hand tend to mix facts with guesses, so nobody
can tell which number came from where, or why one company ranks above
another.

## What it does

| Output | What it is |
|--------|-----------|
| `sources/SOURCES.csv` | 199 facts, one claim per row: company, field, value, claim, source URL, publication year, access date |
| `rubric/MATURITY_RUBRIC.md` | 5 criteria x 0-3 with written thresholds, an n/d rule, the priority formula and two worked examples |
| `tracker/Prospect_Tracker.xlsx` | One row per company: HQ, size, Scope 1/2/3, targets, SBTi, progress, renewable share, levers, **gaps**, scores. Each fact cell has a comment with its `fact_id`; missing facts show `n/d` |
| `briefs/` | 3 outreach briefs (DHL Group, Nestle, Novartis): hook from their own report, 3 discovery questions, next step |
| `deck/Prospect_Intel_Brief.pptx` | 5 slides: methodology, market map, top 5, one case (DHL Group), next steps |

### Result

| Rank | Company | Priority | Maturity | Why now (from their reports) |
|-----:|---------|---------:|---------:|------------------------------|
| 1 | DHL Group | 10.0 | 73 | Scope 1+2 -13.3% vs 2021, target -42% by 2030 |
| 2 | Kuehne+Nagel | 10.0 | 67 | New SBTi targets (April 2026); 30% on-site power target by 2030 |
| 3 | Nestle | 9.5 | 83 | -24.5% vs 2018, target -50% by 2030; factory heat is the open item |
| 4 | Novartis | 9.5 | 83 | -90% Scope 1+2 by 2030; Scope 1 fuel use is what is left |
| 5 | Roche | 8.5 | 92 | Scope 1+2 -45.7% vs 2022, target -70% by 2029 |

Watch list (research first): **Schaeffler**, high on priority but 3 of 5
criteria are n/d. Full ranking: `python src/prioritise.py`.

### What is most often missing (gaps)

Across the 14 companies, counted from the sources reviewed:

- **PPA details**: no PPA found for 9 of 14 (some buy renewable power through
  certificates or supplier contracts instead).
- **Energy-efficiency programme**: 8 of 14 publish no concrete programme or
  savings target in the pages read.
- **On-site generation**: 7 of 14.
- **Progress against the base year**: 4 of 14 give targets but no % progress
  (or have just reset the base year).
- **Scope 1 vs Scope 2 split**: 4 of 14 report only the combined figure.

The pattern: most companies already buy over 90% renewable electricity, so
the gap to their Scope 1+2 targets is mostly fuel and heat (Scope 1), and
that is exactly where the reports are thinnest.

## Architecture

```
 company reports, ESRS E1 pages,         data/universe.csv
 target press releases, Wikipedia        (14 companies, sector, region)
            |                                    |
            v                                    |
 sources/SOURCES.csv  (one row per fact) <-------+
            |   src/check_sources.py: columns, coded values, https URL, dates
            v
 src/facts.py  ->  src/scoring.py  (rubric C1..C5, maturity index, priority)
                         |
                         v
                  src/prioritise.py  (+ data/angles.csv: why now, conversation, role)
                    |            |
                    v            v
 src/build_tracker.py      src/build_deck.py
 tracker/Prospect_Tracker.xlsx   deck/Prospect_Intel_Brief.pptx
```

A fact that is not in `SOURCES.csv` cannot reach the tracker: the builder
reads nothing else. Scores are computed from the facts, so the rubric is
applied the same way to every company.

## Quickstart

Python 3.12+. Works offline: no network calls at build time.

```bash
pip install -r requirements.txt
python src/check_sources.py && python src/build_tracker.py && python src/build_deck.py
```

Other commands:

```bash
python src/prioritise.py        # full ranking and the n/d sensitivity check
python src/sample_facts.py      # the 10 facts for the manual spot check
python src/recalc.py            # Excel formulas recalculated by LibreOffice
```

## Tests

```bash
pytest -q
```

56 tests:
- `test_scoring.py`: every rubric threshold at its boundary, n/d handling,
  and Henkel and DHL Group recalculated by hand (same numbers as the worked
  examples in the rubric).
- `test_sources.py`: `SOURCES.csv` is clean; broken rows (missing URL, bad
  date, illegal coded value, unknown company) are caught.
- `test_priority.py`: top 5 needs 4 of 5 criteria scored; the top 5 keeps at
  least 4 of its 5 names whether n/d counts as 0, 1.5 or 3; every top-5 angle
  and every brief cites only facts of its own company.
- `test_tracker.py`: every fact cell carries its `fact_id` or shows `n/d`;
  each fact appears exactly once; maturity, coverage and priority are Excel
  formulas, and after LibreOffice recalculation they equal the Python values
  (skipped if LibreOffice is not installed, required in CI).
- `test_deck.py`: 5 slides in the order of the brief, top 5 matches the
  ranking, no savings language.

## Limitations

- **Sources reviewed, not every source.** n/d means "not found in the pages
  read", not "the company does not do it". Several n/d values (BMW Group,
  Volkswagen Group, Schaeffler, Kuehne+Nagel) are probably in the full ESRS
  tables and should be filled before calling.
- **Mixed definitions.** Renewable share is the company's own basis
  (purchased, site or total energy), and progress is Scope 1+2 where
  reported, otherwise the headline target. The claim column says which.
- **Different years.** Most data are for 2025; Gedeon Richter is 2023 (latest
  report read). Size comes from Wikipedia infoboxes with mixed years.
- **SBTi status** follows each company's own statement; it was not checked
  against the SBTi target dashboard.
- **Calculated values** (marked "calculated" in the claim) are simple sums or
  percentages of two published numbers, e.g. Krka's -48.7% Scope 1+2.
- **Priority is a heuristic.** The weights (2 x commitment, 1 x each gap, n/d
  = 1.5) are a judgement call, documented and tested for sensitivity.
- **Manual spot check pending.** `docs/SPOT_CHECK.md` lists 10 random facts to
  check by hand against their URLs.
- The market-map chart colours points by sector. PowerPoint shows the colours;
  the LibreOffice preview shows one colour.

## AI-assisted workflow

Built with AI assistance: the web research (finding and reading the reports),
the code and the first drafts of the texts. The facts were read from the
source pages with an AI tool, which can misread a table, so every row keeps
its URL and claim text for checking. Tests and verification reviewed by
hand; the 10-fact spot check in `docs/SPOT_CHECK.md` is the manual step that
confirms the data against the sources.

## License

MIT
