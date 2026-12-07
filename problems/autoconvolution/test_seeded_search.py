from pathlib import Path
import unittest

from compare import radix_score
from seeded_search import certify_transfer, search
from verify import score


class SeededSearchTests(unittest.TestCase):
    def test_quantized_transfer_requires_a_gain_and_preserves_mass(self):
        start = [3, 1]
        reference = score(start)
        self.assertEqual(certify_transfer(start, 0, 1, 0.49, reference), (start, reference))
        self.assertEqual(certify_transfer(start, 1, 0, 1.0, reference), (start, reference))
        improved, exact = certify_transfer(start, 0, 1, 0.9, reference)
        self.assertEqual(improved, [2, 2])
        self.assertEqual(sum(improved), sum(start))
        self.assertLess(exact, reference)
        self.assertEqual(radix_score(improved), exact)
        with self.assertRaisesRegex(ValueError, "zero integral"):
            search([1, -1], seed=1, budget=10)

    def test_seed_is_repeatable_and_both_exact_scores_agree(self):
        baseline = [int(row) for row in Path(__file__).with_name("improved-heights.txt").read_text().splitlines()]
        candidate, exact = search(baseline, seed=1, budget=128)
        self.assertLessEqual(exact, score(baseline))
        self.assertEqual(sum(candidate), sum(baseline))
        self.assertEqual(radix_score(candidate), exact)
        self.assertEqual(search(baseline, seed=1, budget=128), (candidate, exact))
        self.assertEqual(search(baseline, seed=1, budget=0), (baseline, score(baseline)))
