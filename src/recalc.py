"""Recalculate a workbook with LibreOffice (headless) into a temp copy and
return it opened with cached values. Used by the tests and by CI.

    python src/recalc.py   # prints maturity/priority per company from Excel
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from openpyxl import load_workbook

from facts import ROOT

TRACKER = ROOT / "tracker" / "Prospect_Tracker.xlsx"


def soffice() -> str | None:
    return shutil.which("soffice") or shutil.which("libreoffice")


def recalculated(path: Path = TRACKER):
    exe = soffice()
    if exe is None:
        raise RuntimeError("LibreOffice (soffice) not found")
    tmp = Path(tempfile.mkdtemp())
    subprocess.run([exe, f"-env:UserInstallation=file://{tmp}/profile", "--headless",
                    "--calc", "--convert-to", "xlsx", "--outdir", str(tmp / "out"), str(path)],
                   check=True, capture_output=True, timeout=180)
    return load_workbook(tmp / "out" / path.name, data_only=True)


def tracker_values(wb) -> dict[str, dict[str, object]]:
    ws = wb["Tracker"]
    hdr = [c.value for c in ws[1]]
    return {row[0]: dict(zip(hdr, row)) for row in ws.iter_rows(min_row=2, values_only=True)}


if __name__ == "__main__":
    for name, v in tracker_values(recalculated()).items():
        print(f"{name:18s} maturity={v['Maturity index (0-100)']} priority={v['Priority score']}")
