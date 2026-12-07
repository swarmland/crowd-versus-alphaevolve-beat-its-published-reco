from pathlib import Path
from random import Random
import unittest

from symmetry_search import search, symmetric
from verify import normalized_area, read_points


class HeilbronnSymmetryTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[2]
        self.parent = read_points(root / "runs/novelty/heilbronn-13-best.txt")

    def test_affine_symmetry_preserves_exact_score(self):
        alternative = symmetric(self.parent, Random(1))
        self.assertNotEqual(self.parent, alternative)
        self.assertEqual(normalized_area(alternative), normalized_area(self.parent))

    def test_bounded_covariance_and_active_steps_preserve_exact_acceptance(self):
        result = search(self.parent, seed=1, budget=128)
        self.assertGreater(normalized_area(result), normalized_area(self.parent))
        self.assertEqual(search(self.parent, seed=1, budget=128), result)
        self.assertEqual(search(self.parent, seed=1, budget=0), self.parent)
        with self.assertRaisesRegex(ValueError, "degenerate"):
            search([(i, 0) for i in range(12)] + [(0, 1)], seed=1, budget=32)
