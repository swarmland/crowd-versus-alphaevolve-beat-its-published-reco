from pathlib import Path
from random import Random
import unittest

from compare import radix_score
from hybrid import GRID_REFINEMENT
from repair import perturb, repair
from verify import score


class ConvolutionRepairTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[2]
        self.parent = [int(row) for row in (root / "runs/hybrid/autoconvolution-best.txt").read_text().splitlines()]

    def test_local_perturbation_preserves_mass(self):
        original = self.parent.copy()
        scratch = perturb(self.parent, Random(1))
        moved = [index for index, (a, b) in enumerate(zip(self.parent, scratch)) if a != b]
        self.assertEqual(self.parent, original)
        self.assertEqual(len(moved), 2)
        self.assertLess(moved[1] - moved[0], 8)
        self.assertEqual(sum(scratch), sum(self.parent))

    def test_complete_repair_is_reproducible_and_exactly_certified(self):
        improved, exact = repair(self.parent, seed=1, budget=128)
        self.assertLess(exact, score(self.parent))
        self.assertEqual(repair(self.parent, seed=1, budget=128), (improved, exact))
        self.assertEqual(exact, radix_score(improved))
        self.assertEqual(sum(improved), sum(self.parent)*GRID_REFINEMENT)
        self.assertEqual(repair(self.parent, seed=1, budget=0), (self.parent, score(self.parent)))
        with self.assertRaisesRegex(ValueError, "zero integral"):
            repair([1, -1], seed=1, budget=128)
