from fractions import Fraction
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from multires_search import search
import packing_levels
from verify import check, read_circles

ROOT = Path(__file__).resolve().parents[2]


class SquareContinuationTests(TestCase):
    def test_exact_cluster_replay(self):
        parent = read_circles(ROOT / "runs/sdp/square-26-best.txt")
        self.assertEqual(search(parent, seed=1, budget=0), parent)
        with patch.object(packing_levels, "translated", wraps=packing_levels.translated) as move:
            candidate = search(parent, seed=1, budget=24)
        self.assertTrue(any(len(call.args[1]) > 1 for call in move.call_args_list))
        self.assertEqual(candidate, search(parent, seed=1, budget=24))
        self.assertEqual(check(candidate) - check(parent),
                         Fraction("2417103278976146759803248765513/"
                                  "1562500000000000000000000000000000000000000000"))
