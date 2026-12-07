from fractions import Fraction as F
from itertools import combinations
from random import Random
import unittest

from kkt_polish import satisfies_kkt, solve


def exhaustive(lines, bound, curvature):
    points = [F(0), bound]
    if curvature:
        points.extend(b / curvature for _, b in lines if 0 < b / curvature < bound)
    for (a, b), (c, d) in combinations(lines, 2):
        if b != d:
            crossing = (c-a) / (b-d)
            if 0 < crossing < bound:
                points.append(crossing)
    return max(min(a+b*step for a, b in lines) - curvature*step**2/2 for step in points)


class RationalKKTTests(unittest.TestCase):
    def test_rejects_wrong_active_derivatives_and_infeasibility(self):
        lines = [(F(0), F(1)), (F(1), F(-2))]
        self.assertEqual(solve(lines, 2), (F(1, 3), F(1, 3)))
        self.assertFalse(satisfies_kkt(lines, F(2), F(0), F(0), F(0)))
        self.assertFalse(satisfies_kkt(lines, F(2), F(0), F(3), F(-5)))
        self.assertFalse(satisfies_kkt(lines, F(2), F(0), F(1, 3), F(0)))

    def test_resolves_constraints_far_below_binary64_spacing(self):
        epsilon = F(1, 10**80)
        lines = [(F(1), F(1)), (F(1)+epsilon, F(-2))]
        step, value = solve(lines, F(1), curvature=1)
        expected = epsilon / 3
        self.assertEqual(step, expected)
        self.assertEqual(value, F(1) + expected - expected**2 / 2)
        self.assertTrue(satisfies_kkt(lines, F(1), F(1), step, value))

    def test_matches_exhaustive_segments_and_boundaries(self):
        rng = Random(123)
        for _ in range(128):
            lines = [(F(rng.randint(-9, 9), rng.randint(1, 5)), F(rng.randint(-4, 4)))
                     for _ in range(10)]
            bound, curvature = F(rng.randint(0, 8)), F(rng.randint(0, 6))
            step, value = solve(lines, bound, curvature=curvature)
            self.assertEqual(value, exhaustive(lines, bound, curvature))
            self.assertTrue(satisfies_kkt(lines, bound, curvature, step, value))
        with self.assertRaises(ValueError):
            solve([], F(1))
        with self.assertRaises(ValueError):
            solve([(1, 1)], F(1), curvature=-1)
