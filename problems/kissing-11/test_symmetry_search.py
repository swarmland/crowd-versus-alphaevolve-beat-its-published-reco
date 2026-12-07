from decimal import Decimal as D
from fractions import Fraction as F
from random import Random
import unittest

from check_candidate import validate_angles
from polish import polish_direction, unit as decimal_unit
from seeded_search import certify_trial, dot
from symmetry_search import search, symmetric


class KissingSymmetryTests(unittest.TestCase):
    def test_signed_permutation_preserves_integer_gram_matrix(self):
        parent = [(1, 2, 3), (3, 2, -1), (-3, 6, -5)]
        seeded = symmetric(parent, Random(3))
        self.assertNotEqual(seeded, parent)
        self.assertEqual([[dot(a, b) for a in parent] for b in parent],
                         [[dot(a, b) for a in seeded] for b in seeded])

    def test_active_branch_step_and_exactly_checked_extension(self):
        frame = [(D(1), D(0)), (D(-1), D(0))]
        direction = decimal_unit((D(2), D(1)))
        updated, step = polish_direction(direction, frame, F(1, 5), nodes=8)
        self.assertGreater(step, 0)
        self.assertLess(max(dot(updated, p) for p in frame), max(dot(direction, p) for p in frame))

        parent = [(1, 0), (-1, 0)]
        candidate = search(parent, seed=1, budget=96)
        self.assertGreater(len(candidate), len(parent))
        self.assertEqual(search(parent, seed=1, budget=96), candidate)
        self.assertEqual(search(parent, seed=1, budget=0), parent)
        validate_angles(candidate)
        self.assertIsNone(certify_trial((D("0.49"), D("0.872")), [((1, 0), 1)], 4))
