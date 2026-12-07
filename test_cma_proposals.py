from itertools import islice
from random import Random
import unittest

from cma_proposals import minimize, mirrored


class CovarianceProposalTests(unittest.TestCase):
    def test_mirrored_offsets_have_the_same_center(self):
        center = (2.0, 3.0, -4.0)
        pair = list(islice(mirrored(center, (0.5, 1.0, 3.0), Random(5)), 2))
        for left, right, mean in zip(*pair, center):
            self.assertAlmostEqual((left+right)/2, mean)

    def test_adapts_to_anisotropy_and_observes_exact_budget(self):
        calls = []

        def objective(point):
            calls.append(point)
            x, y, z = point
            return (x-0.25)**2 + 30*(y+1)**2 + 500*(z-2)**2

        first = minimize(objective, (10, -8, 5), 2.0, 383, seed=3)
        self.assertEqual(first.evaluations, 383)
        self.assertEqual(len(calls), 383)
        self.assertLess(first.value, 1.0)
        self.assertGreater(len(set(first.variance)), 1)
        self.assertNotEqual(first.sigma, 2.0)
        self.assertEqual(minimize(objective, (10, -8, 5), 2.0, 383, seed=3), first)

    def test_rejects_bad_inputs_and_handles_initial_only_budget(self):
        self.assertEqual(minimize(sum, (2, 1), 1, 1, seed=7).value, 3)
        for mean, sigma, budget in (((), 1, 1), ((0,), -1, 2), ((float("inf"),), 1, 2), ((0,), 1, 0)):
            with self.assertRaises(ValueError):
                minimize(sum, mean, sigma, budget, seed=7)
