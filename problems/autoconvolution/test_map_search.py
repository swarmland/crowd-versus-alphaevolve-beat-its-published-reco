from fractions import Fraction
from pathlib import Path
import unittest
from unittest.mock import patch

from compare import radix_score
import map_search
from map_search import GRID_MASS, polish_step, search, signed_peak
from verify import integer_heights, score


class ConvolutionMapSearchTests(unittest.TestCase):
    def test_signed_peak_polynomial_and_exact_crossing(self):
        self.assertEqual(signed_peak([2, -1], [-1, 1], 1, -4), (4, -6, 2))
        self.assertEqual(polish_step(((5, -4, 0), (1, 4, 0))), Fraction(1, 2))
        self.assertEqual(polish_step(((5, -1, 2),)), Fraction(1, 4))

    def test_seeded_gain_crosses_peaks_and_preserves_signed_mass(self):
        path = Path(__file__).resolve().parents[2] / "runs/cma/autoconvolution-best.txt"
        parent = integer_heights([Fraction(row) for row in path.read_text().splitlines()])
        mass = abs(sum(parent))
        scale = max(1, (GRID_MASS + mass - 1) // mass)
        with patch.object(map_search, "enclose_root", wraps=map_search.enclose_root) as roots:
            candidate, exact = search(parent, seed=1, budget=8)
        self.assertGreater(roots.call_count, 0)
        self.assertEqual(sum(candidate), mass * scale)
        self.assertEqual(exact, score(candidate))
        self.assertEqual(exact, radix_score(candidate))
        self.assertLess(exact, score(parent))
        self.assertEqual(search(parent, seed=1, budget=8), (candidate, exact))
        self.assertEqual(search([-x for x in parent], seed=1, budget=8), (candidate, exact))
        self.assertEqual(search(parent, seed=1, budget=0), (parent, score(parent)))
        with self.assertRaisesRegex(ValueError, "zero integral"):
            search([1, -1] * 75, seed=1, budget=8)


if __name__ == "__main__":
    unittest.main()
