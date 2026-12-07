from fractions import Fraction as F
from pathlib import Path
from random import Random
import unittest

from compare import radix_score
from polish import local_transfer, peak_lines, search
from verify import convolve, score


class ConvolutionPolishTests(unittest.TestCase):
    def test_signed_peak_model_uses_exact_values_and_derivatives(self):
        heights = [1, 1]
        lines = peak_lines(heights, convolve(heights), [1, -1])
        self.assertEqual(lines[:2], [(F(-1, 4), F(-1)), (F(1, 4), F(1))])
        self.assertEqual(lines[2:4], [(F(-1, 2), F(0)), (F(1, 2), F(0))])

    def test_polish_is_exact_repeatable_and_preserves_mass_up_to_scale(self):
        root = Path(__file__).resolve().parents[2]
        parent = [int(row) for row in (root / "runs/repair/autoconvolution-best.txt").read_text().splitlines()]
        candidate, value = search(parent, seed=1, budget=16)
        self.assertLessEqual(value, score(parent))
        self.assertEqual(search(parent, seed=1, budget=16), (candidate, value))
        self.assertEqual(radix_score(candidate), value)
        self.assertEqual(sum(candidate) % sum(parent), 0)
        self.assertEqual(sum(local_transfer(parent, Random(4))), sum(parent))
        with self.assertRaisesRegex(ValueError, "zero integral"):
            search([1, -1], seed=1, budget=16)
