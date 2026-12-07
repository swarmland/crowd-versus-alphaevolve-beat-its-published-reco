from fractions import Fraction
from itertools import combinations
from random import Random
import unittest

from hybrid_lp import maximize_lower_envelope


def exact_optimum(lines, limit):
    breakpoints = [Fraction(0), Fraction(limit)]
    for (a, b), (c, d) in combinations(lines, 2):
        if b != d:
            step = Fraction(c - a, b - d)
            if 0 < step < limit:
                breakpoints.append(step)
    return max(min(a + b * step for a, b in lines) for step in breakpoints)


class BoundedLPTests(unittest.TestCase):
    def test_endpoint_interior_and_plateau(self):
        self.assertEqual(maximize_lower_envelope([(0, 1)], 2), (2, 2))
        self.assertEqual(maximize_lower_envelope([(0, -1)], 2), (0, 0))
        step, level = maximize_lower_envelope([(0, 1), (1, -2)], 2)
        self.assertAlmostEqual(step, 1 / 3)
        self.assertAlmostEqual(level, 1 / 3)
        step, level = maximize_lower_envelope([(0, 1), (1, 0), (3, -1)], 3)
        self.assertTrue(1 <= step <= 2)
        self.assertEqual(level, 1)
        self.assertEqual(maximize_lower_envelope([(2, -1)], 0), (0, 2))

    def test_matches_exact_affine_breakpoints(self):
        rng = Random(7)
        for _ in range(64):
            limit = rng.randint(1, 8)
            lines = [(rng.randint(-20, 20), rng.randint(-9, 9)) for _ in range(7)]
            step, level = maximize_lower_envelope(lines, limit)
            self.assertTrue(0 <= step <= limit)
            self.assertAlmostEqual(level, float(exact_optimum(lines, limit)), places=11)

    def test_rejects_empty_or_invalid_input(self):
        for lines, limit in (
            ([], 1), ([(1, 2)], -1), ([(1, 2)], float("inf")),
            ([(float("nan"), 2)], 1), ([(1, float("inf"))], 0),
        ):
            with self.assertRaises(ValueError):
                maximize_lower_envelope(lines, limit)


def exact_quadratic_optimum(lines, limit, curvature):
    candidates = [Fraction(0), Fraction(limit)]
    for (_, slope) in lines:
        step = Fraction(slope, curvature)
        if 0 < step < limit:
            candidates.append(step)
    for (a, b), (c, d) in combinations(lines, 2):
        if b != d:
            step = Fraction(c-a, b-d)
            if 0 < step < limit:
                candidates.append(step)
    return max(min(a + b*step for a, b in lines) - curvature*step**2/2 for step in candidates)


class BoundedQPTests(unittest.TestCase):
    def test_stationary_point_and_nonsmooth_optimum(self):
        self.assertEqual(maximize_lower_envelope([(2, 3)], 5, curvature=2), (1.5, 4.25))
        step, value = maximize_lower_envelope([(0, 3), (4, -1)], 5, curvature=1)
        self.assertAlmostEqual(step, 1.0)
        self.assertAlmostEqual(value, 2.5)

    def test_matches_exact_stationary_points_and_breakpoints(self):
        rng = Random(11)
        for _ in range(64):
            limit = rng.randint(1, 7)
            curvature = rng.randint(1, 10)
            lines = [(rng.randint(-15, 15), rng.randint(-8, 12)) for _ in range(7)]
            step, value = maximize_lower_envelope(lines, limit, curvature=curvature)
            self.assertTrue(0 <= step <= limit)
            self.assertAlmostEqual(value, float(exact_quadratic_optimum(lines, limit, curvature)),
                                   places=11)

    def test_rejects_invalid_curvature(self):
        for curvature in (-1, float("inf"), float("nan")):
            with self.assertRaisesRegex(ValueError, "curvature"):
                maximize_lower_envelope([(2, 3)], 5, curvature=curvature)
