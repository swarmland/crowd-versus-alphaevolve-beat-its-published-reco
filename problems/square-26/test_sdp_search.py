from fractions import Fraction as F
from pathlib import Path
import unittest
from unittest.mock import patch

import packing_sdp
from sdp_search import search
from verify import check, read_circles


class SquareSdpSearchTests(unittest.TestCase):
    def test_exact_clearance_rounds_down(self):
        radius = packing_sdp.clearance(F(1), F(1), [(F(2), F(2), F(1, 4))], (-1, 4, -1, 4))
        self.assertTrue(0 <= 2 - (radius + F(1, 4))**2 < F("1e-38"))

    def test_moments_and_rational_polish_give_a_certified_internal_delta(self):
        path = Path(__file__).resolve().parents[2] / "runs/milp/square-26-best.txt"
        parent = read_circles(path)
        with patch.object(packing_sdp, "contact_signs", wraps=packing_sdp.contact_signs) as moments:
            with patch.object(packing_sdp, "polish", wraps=packing_sdp.polish) as polish:
                best = search(parent, seed=1, budget=16)
        self.assertEqual(moments.call_count, 16)
        self.assertGreater(polish.call_count, 0)
        self.assertGreater(check(best), check(parent))
        self.assertEqual(search(parent, seed=1, budget=16), best)
        with self.assertRaisesRegex(ValueError, "overlapping circles"):
            check([best[1], *best[1:]])


if __name__ == "__main__":
    unittest.main()
