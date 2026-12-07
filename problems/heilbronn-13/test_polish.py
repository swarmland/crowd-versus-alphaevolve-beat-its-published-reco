from fractions import Fraction as F
from math import lcm
from pathlib import Path
import unittest

from hybrid import linearized_areas
from polish import GRID, search
from verify import normalized_area, read_points


class HeilbronnPolishTests(unittest.TestCase):
    def test_quotient_gradients_are_rational(self):
        points = [(F(0), F(0)), (F(2), F(0)), (F(2), F(1)), (F(0), F(1))]
        level, gradient = linearized_areas(points)[0]
        self.assertEqual(level, F(1, 2))
        self.assertEqual(gradient[2], F(1, 8))
        self.assertTrue(all(isinstance(value, F) for value in gradient))

    def test_exact_polish_uses_a_fixed_grid_and_rejects_degeneracy(self):
        root = Path(__file__).resolve().parents[2]
        parent = read_points(root / "runs/repair/heilbronn-13-best.txt")
        candidate = search(parent, seed=1, budget=16)
        self.assertGreaterEqual(normalized_area(candidate), normalized_area(parent))
        self.assertEqual(search(parent, seed=1, budget=16), candidate)
        denominator = lcm(GRID, *(value.denominator for point in parent for value in point))
        self.assertTrue(all(denominator % value.denominator == 0 for point in candidate for value in point))
        with self.assertRaisesRegex(ValueError, "degenerate"):
            search([(i, 0) for i in range(12)] + [(0, 1)], seed=1, budget=16)
