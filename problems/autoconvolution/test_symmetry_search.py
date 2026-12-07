from pathlib import Path
from random import Random
import unittest

from compare import radix_score
from symmetry_search import search, symmetric
from verify import score


class SignedConvolutionSymmetryTests(unittest.TestCase):
    def test_sign_and_reversal_preserve_exact_scores(self):
        parent = [1, -5, 3, -7, 2]
        for seed in range(8):
            alternative = symmetric(parent, Random(seed))
            self.assertEqual(score(alternative), score(parent))
            self.assertEqual(radix_score(alternative), score(parent))

    def test_covariance_and_active_refinement_repeat_exactly(self):
        root = Path(__file__).resolve().parents[2]
        parent = [int(row) for row in (root / "runs/novelty/autoconvolution-best.txt").read_text().splitlines()]
        candidate, exact = search(parent, seed=1, budget=128)
        self.assertLess(exact, score(parent))
        self.assertEqual(search(parent, seed=1, budget=128), (candidate, exact))
        self.assertEqual(radix_score(candidate), exact)
        self.assertEqual(sum(candidate) % sum(parent), 0)
        self.assertEqual(search(parent, seed=1, budget=0), (parent, score(parent)))
