from pathlib import Path
from random import Random
import unittest

from compare import radix_score
from hybrid import GRID_REFINEMENT, propose, quantize, search, variation
from verify import score


class HybridConvolutionTests(unittest.TestCase):
    def test_convolution_first_variation(self):
        self.assertEqual(variation([0.5, 0.5], [1, -1]), [1, 0, -1])

    def test_hybrid_step_is_mass_preserving_and_can_improve(self):
        parent = [300, 100]
        proposal = propose([0.75, 0.25], Random(3), 0.25)
        candidate = quantize(parent, proposal)
        self.assertEqual(sum(candidate), sum(parent))
        self.assertLess(score(candidate), score(parent))
        self.assertEqual(radix_score(candidate), score(candidate))
        self.assertEqual(sum(quantize([20, 10, 10], [0.013, 0.013, -0.026])), 40)

    def test_pinned_archive_run_is_reproducible_and_improves(self):
        root = Path(__file__).resolve().parents[2]
        parent = [int(row) for row in (root / "runs/evolution/autoconvolution-best.txt").read_text().splitlines()]
        result, exact = search(parent, seed=1, budget=128)
        self.assertEqual(search(parent, seed=1, budget=128), (result, exact))
        self.assertEqual(radix_score(result), exact)
        self.assertLess(exact, score(parent))
        self.assertEqual(sum(result), sum(parent)*GRID_REFINEMENT)
        self.assertEqual(search(parent, seed=1, budget=0), (parent, score(parent)))
        with self.assertRaisesRegex(ValueError, "zero integral"):
            search([1, -1], seed=1, budget=16)
