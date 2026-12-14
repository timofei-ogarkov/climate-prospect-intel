"""Load the sourced facts and the company universe.

`sources/SOURCES.csv` is the single source of truth: one row per claim, each
with a URL, publication year and access date. A field with no row is "n/d".
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "sources" / "SOURCES.csv"
UNIVERSE = ROOT / "data" / "universe.csv"

ND = "n/d"

# Allowed fields and, where the value is coded, the allowed values.
FIELDS: dict[str, set[str] | None] = {
    "hq": None,
    "size": None,
    "scope1_t": None,
    "scope2_mb_t": None,
    "scope12_t": None,
    "scope3_t": None,
    "scope3_coverage": {"full", "partial", "none"},
    "ghg_data_year": None,
    "net_zero_target": None,
    "net_zero_scope": {"value_chain", "operations"},
    "interim_target": None,
    "climate_ambition": None,
    "sbti_status": {"validated", "not_validated"},
    "progress_pct": None,
    "progress_basis": None,
    "renewable_share_pct": None,
    "lever_ppa": {"yes"},
    "lever_onsite": {"yes"},
    "lever_efficiency": {"yes"},
    "disclosure_note": None,
}
NUMERIC = {"scope1_t", "scope2_mb_t", "scope12_t", "scope3_t", "progress_pct", "renewable_share_pct"}
SOURCE_COLUMNS = ["fact_id", "company", "field", "value", "claim", "source_url",
                  "publication_year", "accessed_date"]


def read_csv(path: Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_universe(path: Path = UNIVERSE) -> list[dict[str, str]]:
    return read_csv(path)


def load_sources(path: Path = SOURCES) -> list[dict[str, str]]:
    return read_csv(path)


def facts_by_company(rows: list[dict[str, str]]) -> dict[str, dict[str, dict[str, str]]]:
    """{company: {field: row}}. A field may appear once per company."""
    out: dict[str, dict[str, dict[str, str]]] = {}
    for r in rows:
        comp = out.setdefault(r["company"], {})
        if r["field"] in comp:
            raise ValueError(f"duplicate fact {r['company']}/{r['field']}")
        comp[r["field"]] = r
    return out


def value(facts: dict[str, dict[str, str]], field: str) -> str:
    row = facts.get(field)
    return row["value"] if row else ND


def number(facts: dict[str, dict[str, str]], field: str) -> float | None:
    v = value(facts, field)
    return None if v == ND else float(v)
