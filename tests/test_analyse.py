import unittest

from gapfinder import Plant, analyse, rank
from gapfinder.analyse import first_fault
from gapfinder.synth import FAULTS, OUTAGES, fleet


def small(changes=None, days=20):
    """Eight equal plants making 40 kWh a day, with some days changed."""
    plants = [Plant(f"P{i}", "North", 10) for i in range(8)]
    readings = {p.id: [40.0] * days for p in plants}
    for (plant, day), value in (changes or {}).items():
        readings[plant][day] = value
    return plants, readings


class Gaps(unittest.TestCase):
    def test_a_gap_does_not_lower_performance(self):
        findings = analyse(*small({("P0", d): None for d in range(5, 15)}))
        self.assertAlmostEqual(findings[0].performance, 1.0)
        self.assertEqual(findings[0].coverage, 0.5)
        self.assertEqual(findings[0].action, "fix the data feed")

    def test_a_real_zero_does(self):
        findings = analyse(*small({("P0", d): 0.0 for d in range(5, 15)}))
        self.assertAlmostEqual(findings[0].performance, 0.5)
        self.assertEqual(findings[0].fault_from, 5)
        self.assertEqual(findings[0].action, "send a technician")

    def test_gaps_inside_a_fault_do_not_hide_it(self):
        self.assertEqual(first_fault([1, 0.4, None, 0.4, None, None, 0.4, 0.4, 1]), 1)

    def test_gaps_never_make_a_fault(self):
        self.assertIsNone(first_fault([1, None, None, None, None, None, 1]))

    def test_no_readings_at_all_is_unknown_not_bad(self):
        plants, readings = small()
        readings["P0"] = [None] * 20
        finding = analyse(plants, readings)[0]
        self.assertIsNone(finding.performance)
        self.assertEqual(finding.action, "fix the data feed")


class Neighbours(unittest.TestCase):
    def test_a_cloudy_week_is_not_a_fault(self):
        cloudy = {(f"P{i}", d): 9.0 for i in range(8) for d in range(6, 13)}
        self.assertTrue(all(f.action == "nothing to do" for f in analyse(*small(cloudy))))

    def test_a_roof_that_faces_the_wrong_way_is_not_a_fault(self):
        self.assertEqual(analyse(*small({("P3", d): 28.0 for d in range(20)}))[3].action, "nothing to do")

    def test_uneven_data_is_refused(self):
        plants, readings = small()
        readings["P1"].pop()
        with self.assertRaises(ValueError):
            analyse(plants, readings)


class WholeFleet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        plants, readings, _ = fleet()
        cls.findings = analyse(plants, readings)

    def test_finds_every_fault_and_invents_none(self):
        self.assertEqual({f.plant.id for f in self.findings if f.action == "send a technician"}, set(FAULTS))

    def test_fault_dates_are_close(self):
        for f in self.findings:
            if f.plant.id in FAULTS:
                self.assertLessEqual(abs(f.fault_from - FAULTS[f.plant.id][0]), 3)

    def test_counting_gaps_as_zero_blames_healthy_plants(self):
        worst = [f.plant.id for f in rank(self.findings, gaps_as_zero=True)[:10]]
        self.assertGreaterEqual(len(set(worst) & set(OUTAGES)), 5)
        self.assertEqual({f.plant.id for f in rank(self.findings)[:4]}, set(FAULTS))
