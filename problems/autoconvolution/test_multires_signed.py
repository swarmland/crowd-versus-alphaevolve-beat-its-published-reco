from fractions import Fraction
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import multires_search
from compare import radix_score
from verify import integer_heights, score

ROOT = Path(__file__).resolve().parents[2]


class SignedContinuationTests(TestCase):
    def test_exact_forward_levels_and_peak_check(self):
        values = (ROOT / "runs/sdp/autoconvolution-best.txt").read_text().splitlines()
        parent = integer_heights(list(map(Fraction, values)))
        with patch.object(multires_search, "propose", wraps=multires_search.propose) as propose:
            candidate, bound = multires_search.search(parent, seed=1, budget=24)
        self.assertEqual(len(propose.call_args_list), 24)
        self.assertEqual({call.args[3] for call in propose.call_args_list},
                         set(multires_search.SCALES))
        self.assertGreater(sum(candidate), 0)
        self.assertEqual(score(candidate), bound)
        self.assertEqual(radix_score(candidate), bound)
        self.assertLess(bound, score(parent))

    def test_rejects_zero_signed_mass(self):
        with self.assertRaises((ValueError, ZeroDivisionError)):
            multires_search.search([1, -1] * 75, seed=1, budget=1)
