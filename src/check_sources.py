"""Validate SOURCES.csv: every fact is complete, coded values are legal,
every company belongs to the universe. Exit code 1 on any problem.

    python src/check_sources.py
"""
from __future__ import annotations

import re
import sys

from facts import FIELDS, NUMERIC, SOURCE_COLUMNS, facts_by_company, load_sources, load_universe

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
YEAR = re.compile(r"^(19|20)\d{2}$")


def problems(rows, universe) -> list[str]:
    errs: list[str] = []
    names = {u["company"] for u in universe}
    ids = set()
    for r in rows:
        fid = r.get("fact_id", "?")
        if list(r.keys()) != SOURCE_COLUMNS:
            errs.append(f"{fid}: columns {list(r.keys())}")
            continue
        if fid in ids:
            errs.append(f"{fid}: duplicate fact_id")
        ids.add(fid)
        if r["company"] not in names:
            errs.append(f"{fid}: company {r['company']!r} not in universe")
        if r["field"] not in FIELDS:
            errs.append(f"{fid}: unknown field {r['field']!r}")
            continue
        allowed = FIELDS[r["field"]]
        if allowed is not None and r["value"] not in allowed:
            errs.append(f"{fid}: value {r['value']!r} not in {sorted(allowed)}")
        if r["field"] in NUMERIC:
            try:
                float(r["value"])
            except ValueError:
                errs.append(f"{fid}: {r['field']} must be numeric, got {r['value']!r}")
        for col in ("value", "claim"):
            if not r[col].strip():
                errs.append(f"{fid}: empty {col}")
        if not r["source_url"].startswith("https://"):
            errs.append(f"{fid}: source_url must be https")
        if not (YEAR.match(r["publication_year"]) or r["publication_year"] == "undated"):
            errs.append(f"{fid}: publication_year {r['publication_year']!r}")
        if not DATE.match(r["accessed_date"]):
            errs.append(f"{fid}: accessed_date {r['accessed_date']!r}")
    try:
        facts_by_company(rows)
    except ValueError as e:
        errs.append(str(e))
    return errs


def main() -> int:
    rows, universe = load_sources(), load_universe()
    errs = problems(rows, universe)
    for e in errs:
        print("FAIL", e)
    covered = {r["company"] for r in rows}
    print(f"{len(rows)} facts, {len(covered)}/{len(universe)} companies, {len(errs)} problems")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
