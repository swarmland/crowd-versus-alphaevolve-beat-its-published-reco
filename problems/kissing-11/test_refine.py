import unittest

from check_candidate import squared_norm, validate_angles
from refine import refine, replace_direction


class RefinementTests(unittest.TestCase):
    def test_replacement_rejects_parallel_rescaling_and_conflict(self):
        points = [(2, 0), (-2, 0)]
        norms = list(map(squared_norm, points))
        self.assertFalse(replace_direction(points, norms, 0, (3, 0)))
        self.assertFalse(replace_direction(points, norms, 0, (-2, 0)))
        self.assertEqual(points, [(2, 0), (-2, 0)])
        self.assertTrue(replace_direction(points, norms, 0, (2, 1)))
        self.assertEqual(points, [(2, 1), (-2, 0)])
        validate_angles(points)

    def test_refiner_does_not_lose_directions_and_is_repeatable(self):
        current = [(3, 0), (-3, 0)]
        candidate, retained = refine(current, seed=3, budget=32)
        self.assertGreaterEqual(len(candidate), len(current))
        self.assertGreater(retained, 0)
        self.assertEqual(refine(current, seed=3, budget=32), (candidate, retained))
        self.assertEqual(refine(current, seed=3, budget=0), (current, 0))
        validate_angles(candidate)
