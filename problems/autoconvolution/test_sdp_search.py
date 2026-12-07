from pathlib import Path
from fractions import Fraction
import unittest
from unittest.mock import patch

from compare import radix_score
import sdp_search
from verify import integer_heights, score


class ConvolutionSdpSearchTests(unittest.TestCase):
    def test_rounds_zero_mass_groups_and_checks_the_full_profile(self):
        path = Path(__file__).resolve().parents[2] / "runs/milp/autoconvolution-best.txt"
        parent = integer_heights([Fraction(row) for row in path.read_text().splitlines()])
        with patch.object(sdp_search, "contact_signs", wraps=sdp_search.contact_signs) as moments:
            with patch.object(sdp_search, "polish", wraps=sdp_search.polish) as polish:
                result, exact = sdp_search.search(parent, seed=1, budget=16)
        self.assertEqual(moments.call_count, 16)
        self.assertGreater(polish.call_count, 0)
        mass = abs(sum(parent))
        scale = max(1, (sdp_search.GRID_MASS + mass - 1) // mass)
        self.assertEqual(sum(result), mass * scale)
        self.assertEqual(score(result), radix_score(result))
        self.assertEqual(score(result), exact)
        self.assertLess(exact, score(parent))
        self.assertEqual(sdp_search.search(parent, seed=1, budget=16), (result, exact))
        self.assertEqual(sdp_search.search(parent, seed=1, budget=0), (parent, score(parent)))

    def test_zero_integral_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "zero integral"):
            sdp_search.search([1, -1] * 75, seed=1, budget=16)


if __name__ == "__main__":
    unittest.main()
