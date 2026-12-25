"""Tells a plant that made no power from a plant nobody heard from.

Each plant is compared with its neighbours on the same day, so a cloudy week does not
look like a fault. A missing reading is never counted, never filled in and never
turned into zero. It is reported as what it is: a problem with the data feed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from statistics import median

LOW = 0.78  # below this share of the plant's own normal, a day counts as low
MIN_DAYS = 4  # this many low days in a row make a fault
MIN_PEERS = 4  # fewer neighbours than this on a day is not enough to compare with


@dataclass(frozen=True)
class Plant:
    id: str
    region: str
    size_kwp: float


@dataclass
class Finding:
    plant: Plant
    performance: float | None  # share of what its neighbours suggest, over days with a reading
    coverage: float  # share of days with a reading
    ratios: list[float | None] = field(repr=False, default_factory=list)  # one per day, None where unknown
    fault_from: int | None = None  # first day of a run of low days
    longest_gap: int = 0

    @property
    def action(self) -> str:
        if self.fault_from is not None:
            return "send a technician"
        if self.longest_gap >= 3 or self.coverage < 0.9:
            return "fix the data feed"
        return "nothing to do"


def analyse(plants: list[Plant], readings: dict[str, list[float | None]]) -> list[Finding]:
    """readings holds kWh per day for each plant ID, with None where no reading arrived."""
    days = len(next(iter(readings.values())))
    if any(len(r) != days for r in readings.values()):
        raise ValueError("Every plant needs the same number of days.")

    # kWh per kWp makes a small roof and a large roof comparable.
    yields = {p.id: [None if v is None else v / p.size_kwp for v in readings[p.id]] for p in plants}
    expected = {}
    for region in {p.region for p in plants}:
        peers = [p.id for p in plants if p.region == region]
        for d in range(days):
            seen = [yields[i][d] for i in peers if yields[i][d] is not None]
            expected[region, d] = median(seen) if len(seen) >= MIN_PEERS else None

    findings = []
    for p in plants:
        raw = [
            y / e if y is not None and (e := expected[p.region, d]) else None
            for d, y in enumerate(yields[p.id])
        ]
        # Some roofs face the wrong way and always make a little less. Compare each
        # plant with its own good days, so only a change stands out. The 85th
        # percentile still finds "good" when a fault covers most of the period.
        known = sorted(r for r in raw if r is not None)
        normal = known[int(0.85 * (len(known) - 1))] if known else None
        ratios = [None if r is None or not normal else r / normal for r in raw]
        found = [r for r in ratios if r is not None]
        findings.append(
            Finding(
                plant=p,
                performance=sum(found) / len(found) if found else None,
                coverage=sum(v is not None for v in readings[p.id]) / days,
                ratios=ratios,
                fault_from=first_fault(ratios),
                longest_gap=longest_run(v is None for v in readings[p.id]),
            )
        )
    return findings


def first_fault(ratios: list[float | None]) -> int | None:
    """The first day of a run of low days. A gap neither starts, extends nor ends a run."""
    start, count = None, 0
    for day, r in enumerate(ratios):
        if r is None:
            continue
        if r < LOW:
            start = day if count == 0 else start
            count += 1
            if count >= MIN_DAYS:
                return start
        else:
            count = 0
    return None


def longest_run(flags) -> int:
    best = run = 0
    for f in flags:
        run = run + 1 if f else 0
        best = max(best, run)
    return best


def rank(findings: list[Finding], gaps_as_zero: bool = False) -> list[Finding]:
    """Worst first. gaps_as_zero shows the common mistake: missing days drag a healthy plant down."""

    def score(f: Finding) -> float:
        if gaps_as_zero:
            return sum(r or 0 for r in f.ratios) / len(f.ratios)
        return f.performance if f.performance is not None else 1.0

    return sorted(findings, key=score)
