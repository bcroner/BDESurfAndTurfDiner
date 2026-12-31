"""Run with: python3 -m unittest discover tests"""
import sys
import unittest
from datetime import date, datetime
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_repo
import dry_age_tracker as dry
import prep_timer
import recipes as r
import steakhouse_calc as calc


class Tests(unittest.TestCase):
    def test_repo_is_clean(self):
        self.assertEqual(check_repo.problems()[0], [])

    def test_quantities(self):
        self.assertEqual(r.parse_qty("1 1/2 cups"), (Fraction(3, 2), "cups"))
        self.assertEqual(r.parse_qty("1x"), (1, ""))
        self.assertEqual(r.parse_qty("pinch")[0], None)
        self.assertEqual(r.show_qty(Fraction(9, 4)), "2 1/4")
        self.assertEqual(r.show_qty(Fraction(2, 3)), "2/3")

    def test_times(self):
        self.assertEqual(r.total_minutes("1 hr 30 min + 24 hr marinade"), 90 + 1440)
        self.assertEqual(r.total_minutes("6 hr + 4 day cure"), 360 + 5760)
        self.assertEqual(r.total_minutes("1 hr + overnight brine"), 60 + 720)

    def test_allergens(self):
        self.assertEqual(r.allergens("* **1 cup** peanut butter"), ["peanuts"])
        self.assertEqual(r.allergens("* **1 lb** oyster mushrooms"), [])
        self.assertEqual(r.allergens("* **1 cup** coconut milk"), ["coconut"])
        self.assertIn("fish", r.allergens("* **1 tsp** Worcestershire sauce"))
        # inherited through a link
        self.assertIn("egg", r.allergens("* **1 cup** [sauce](../sauces_and_butters/hollandaise.md)"))

    def test_bath_time(self):
        one, two = (calc.bath_minutes(t, 129.5) for t in (1, 2))
        self.assertAlmostEqual(two / one, 4)
        # the 2.25 in ribeye card calls for 2.5 hours
        self.assertTrue(130 < calc.bath_minutes(2.25, 129.5) < 160)

    def test_dry_age(self):
        rows = [(date(2027, 1, 1), 20.0, 36, 80), (date(2027, 2, 15), 17.0, 42, 80)]
        text = dry.summarize(rows, 20, 20)
        self.assertIn("Day 45: 17.00 lb, 15.0% lost", text)
        self.assertIn("$29.41", text)
        self.assertIn("STOP", text)

    def test_prep_order(self):
        rows = prep_timer.schedule(datetime(2027, 2, 14, 19), [r.find("creme_brulee"), r.find("sizzling_500f")])
        self.assertIn("Vanilla", rows[1][2])
        self.assertEqual(rows[1][0], datetime(2027, 2, 14, 13, 45))


if __name__ == "__main__":
    unittest.main()
