from fractions import Fraction as F
from random import Random
import unittest

from active_branch import branch
from kkt_polish import solve


class ActiveBranchTests(unittest.TestCase):
    def test_active_crossing_closes_bound(self):
        lines = [(0, 3), (4, -1)]
        result = branch(lines, 5, curvature=1, nodes=4)
        self.assertEqual((result.step, result.value, result.upper_bound), (F(1), F(5, 2), F(5, 2)))
        self.assertEqual(result.expanded, 1)

    def test_interval_bounds_contain_exact_kkt_optimum_as_budget_grows(self):
        rng = Random(7)
        for _ in range(64):
            lines = [(rng.randint(-9, 9), rng.randint(-6, 6)) for _ in range(8)]
            reference_bound = rng.randint(1, 8)
            curvature = rng.randint(0, 7)
            start = F(reference_bound, 3)
            _, optimum = solve(lines, reference_bound, curvature=curvature)
            before = branch(lines, reference_bound, initial=start, curvature=curvature, nodes=0)
            after = branch(lines, reference_bound, initial=start, curvature=curvature, nodes=10)
            self.assertLessEqual(before.value, after.value)
            self.assertLessEqual(after.value, optimum)
            self.assertLessEqual(optimum, after.upper_bound)
            self.assertLessEqual(after.upper_bound, before.upper_bound)
            low = min(F(a) + F(b)*after.step for a, b in lines) - curvature*after.step**2/2
            self.assertEqual(low, after.value)

    def test_bad_inputs_and_trivial_interval(self):
        self.assertEqual(branch([(2, 3)], 0).upper_bound, 2)
        with self.assertRaises(ValueError):
            branch([], 1)
        with self.assertRaises(ValueError):
            branch([(1, 2)], 1, initial=2)
