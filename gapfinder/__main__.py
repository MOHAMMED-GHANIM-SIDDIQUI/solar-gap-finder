"""python3 -m gapfinder                 the made-up fleet
python3 -m gapfinder readings.csv    your own: plant, region, size_kwp, date, kwh (leave kwh empty if missing)"""

import csv
import sys

from . import Plant, analyse, rank
from .synth import fleet

if len(sys.argv) > 1:
    rows = list(csv.DictReader(open(sys.argv[1], newline="")))
    dates = sorted({r["date"] for r in rows})
    plants = list({r["plant"]: Plant(r["plant"], r["region"], float(r["size_kwp"])) for r in rows}.values())
    readings = {p.id: [None] * len(dates) for p in plants}
    for r in rows:
        if r["kwh"].strip():
            readings[r["plant"]][dates.index(r["date"])] = float(r["kwh"])
else:
    plants, readings, _ = fleet()

findings = analyse(plants, readings)
for action in ("send a technician", "fix the data feed"):
    hits = [f for f in rank(findings) if f.action == action]
    print(f"{action.capitalize()}: {len(hits)}")
    for f in hits:
        extra = f"low since day {f.fault_from + 1}" if f.fault_from is not None else f"longest gap {f.longest_gap} days"
        print(f"  {f.plant.id}  {f.plant.region:8} performance {f.performance:4.0%}, readings on {f.coverage:4.0%} of days, {extra}")
print(f"Nothing to do: {sum(f.action == 'nothing to do' for f in findings)}")

wrong = [f for f in rank(findings, gaps_as_zero=True)[:10] if f.fault_from is None]
print(f"\nIf gaps counted as zero, {len(wrong)} of the 10 worst plants would be healthy ones: {', '.join(f.plant.id for f in wrong)}")
