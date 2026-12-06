import unittest
from fractions import Fraction
from pathlib import Path

from verify import check


class PackingTests(unittest.TestCase):
    def setUp(self):
        rows = Path(__file__).with_name("circles.txt").read_text().splitlines()
        self.points = [tuple(map(Fraction, row.split())) for row in rows]

    def test_original(self):
        self.assertEqual(check(self.points), Fraction(236583213341676313, 100000000000000000))

    def test_overlap(self):
        self.points[0] = self.points[1]
        with self.assertRaisesRegex(ValueError, "overlap"):
            check(self.points)

    def test_invalid_radii_and_containment(self):
        for circle in [(10, 10, 1), (1, 1, 0)]:
            with self.assertRaises(ValueError):
                check([circle] + self.points[1:])

    def test_below_baseline(self):
        with self.assertRaisesRegex(ValueError, "below"):
            check([(x, y, r/2) for x, y, r in self.points])
