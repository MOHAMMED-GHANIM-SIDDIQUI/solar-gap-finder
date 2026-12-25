"""A made-up fleet: 75 rooftops, 120 days, a few real faults and a lot of missing readings."""

from __future__ import annotations

import math
import random

from .analyse import Plant

DAYS = 120
REGIONS = {"North": 27, "West": 26, "Central": 22}
FAULTS = {"P09": (54, 0.45, "One inverter down"), "P31": (71, 0.62, "Two strings off"), "P58": (28, 0.55, "Breaker tripped"), "P66": (88, 0.3, "Inverter failed")}
OUTAGES = {"P04": [(20, 62)], "P17": [(70, 108)], "P23": [(5, 40)], "P40": [(48, 92)], "P52": [(84, 119)], "P61": [(12, 34), (75, 96)], "P72": [(30, 58)]}


def fleet(seed: int = 12):
    """Returns plants, readings (kWh or None) and the truth about the faults."""
    rng = random.Random(seed)
    plants = []
    for region, count in REGIONS.items():
        for _ in range(count):
            plants.append(Plant(f"P{len(plants) + 1:02d}", region, rng.choice([25, 40, 60, 100, 150, 220, 330, 500])))

    sky = {}
    for region in REGIONS:
        cloud = 0.0
        for d in range(DAYS):
            cloud = 0.72 * cloud + rng.random() * 0.34
            sky[region, d] = max(0.25, 1.08 - max(0, cloud - 0.35) * 1.25)

    readings = {}
    for p in plants:
        roof = rng.uniform(0.9, 1.04)
        row = []
        for d in range(DAYS):
            season = 4.3 + 0.7 * math.sin((d - 20) / DAYS * math.pi)
            kwh = p.size_kwp * season * sky[p.region, d] * roof * rng.gauss(1, 0.035)
            if p.id in FAULTS and d >= FAULTS[p.id][0]:
                kwh *= FAULTS[p.id][1]
            missing = any(a <= d <= b for a, b in OUTAGES.get(p.id, [])) or rng.random() < 0.02
            row.append(None if missing else round(kwh, 1))
        readings[p.id] = row
    # One portal was down for everyone it serves, which happens more often than a broken panel.
    for i, p in enumerate(plants):
        if p.region == "West" and i % 3 == 0:
            for d in range(60, 64):
                readings[p.id][d] = None
    return plants, readings, {k: v[2] for k, v in FAULTS.items()}
