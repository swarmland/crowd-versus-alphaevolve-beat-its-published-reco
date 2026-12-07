from fractions import Fraction
from pathlib import Path
import unittest

from compare import radix_score
from refine import refine
from verify import score


class ArchiveRefinementTests(unittest.TestCase):
    def test_exact_witness_preserves_or_lowers_parent_objective(self):
        parent = [Fraction(row) for row in
                  Path(__file__).with_name("improved-heights.txt").read_text().splitlines()]
        candidate = refine(parent, seed=4, budget=32)
        self.assertLessEqual(score(candidate), score(parent))
        self.assertEqual(score(candidate), radix_score(candidate))
        self.assertEqual(refine(parent, seed=4, budget=32), candidate)
        self.assertEqual(refine([h / 7 for h in parent], seed=4, budget=0), parent)

    def test_bad_shape_or_zero_mass_cannot_be_refined(self):
        with self.assertRaisesRegex(ValueError, "150 heights"):
            refine([1, -1], seed=1, budget=32)
        with self.assertRaisesRegex(ValueError, "zero integral"):
            refine([1, -1] + [0] * 148, seed=1, budget=32)
