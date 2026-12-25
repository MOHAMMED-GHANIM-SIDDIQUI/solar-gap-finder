"""Runs the analysis on the made-up fleet and saves it for the live page.

    python3 build_page_data.py          write site/data.json
    python3 build_page_data.py --check  fail if the saved file is out of date (used in CI)
"""

import json
import sys
from pathlib import Path

from gapfinder import analyse, rank
from gapfinder.synth import DAYS, fleet


def build() -> str:
    plants, readings, truth = fleet()
    findings = analyse(plants, readings)
    right, wrong = rank(findings), rank(findings, gaps_as_zero=True)
    return json.dumps({
        "days": DAYS,
        "right": [f.plant.id for f in right],
        "wrong": [f.plant.id for f in wrong],
        "plants": [{
            "id": f.plant.id, "region": f.plant.region, "kwp": f.plant.size_kwp, "action": f.action,
            "performance": round(f.performance, 3), "coverage": round(f.coverage, 3), "fault_from": f.fault_from,
            "longest_gap": f.longest_gap, "truth": truth.get(f.plant.id),
            "ratios": [None if r is None else round(r, 2) for r in f.ratios], "kwh": readings[f.plant.id],
        } for f in findings],
    }, separators=(",", ":")) + "\n"


if __name__ == "__main__":
    target = Path(__file__).parent / "site/data.json"
    if "--check" in sys.argv:
        if target.read_text() != build():
            raise SystemExit("site/data.json is out of date. Run python3 build_page_data.py")
        print("site/data.json is up to date")
    else:
        target.write_text(build())
        print("Wrote site/data.json")
