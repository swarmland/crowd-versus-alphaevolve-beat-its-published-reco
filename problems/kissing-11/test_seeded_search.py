import unittest

from check_candidate import validate_angles
from seeded_search import certify_trial, extend


class SeededSearchTests(unittest.TestCase):
    def test_rounding_can_break_a_float_angle(self):
        existing = [((1, 0), 1)]
        proposal = (0.49, 0.872)
        self.assertLess(4 * proposal[0]**2, sum(value**2 for value in proposal))
        self.assertIsNone(certify_trial(proposal, existing, 4))
        self.assertEqual(certify_trial(proposal, existing, 1000), (490, 872))
        self.assertIsNone(certify_trial((float("inf"), 0), existing, 1000))

    def test_seeded_extension_on_small_fixture(self):
        points = [(1, 0), (-1, 0)]
        found = extend(points, seed=7, budget=48)
        self.assertGreater(len(found), len(points))
        self.assertEqual(extend(points, seed=7, budget=48), found)
        self.assertEqual(extend(points, seed=7, budget=0), points)
        validate_angles(found)
