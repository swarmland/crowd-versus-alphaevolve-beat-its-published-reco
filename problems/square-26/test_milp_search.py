from fractions import Fraction as F
from pathlib import Path
import unittest
from unittest.mock import patch

from milp_search import search
import packing_milp
from verify import check, read_circles


class SquareMilpSearchTests(unittest.TestCase):
    def test_pair_homotopy_stays_on_feasible_side(self):
        with patch.object(packing_milp, "track_contact",
                          wraps=packing_milp.track_contact) as roots:
            radius = packing_milp.clearance((F(1), F(1)), [(F(2), F(2), F(1, 4))],
                                           (-1, 4, -1, 4))
        self.assertGreater(roots.call_count, 0)
        self.assertTrue(0 <= 2 - (radius + F(1, 4))**2 < F(1, 10**34))

    def test_eight_ray_models_improve_pinned_parent(self):
        path = Path(__file__).resolve().parents[2] / "runs/map/square-26-best.txt"
        parent = read_circles(path)
        with patch.object(packing_milp, "select", wraps=packing_milp.select) as choices:
            candidate = search(parent, seed=1, budget=16)
        self.assertEqual(choices.call_count, 16)
        self.assertTrue(all(len(call.args[0]) == 8 for call in choices.call_args_list))
        self.assertGreater(check(candidate), check(parent))
        self.assertEqual(search(parent, seed=1, budget=16), candidate)
        self.assertIs(search(parent, seed=1, budget=0), parent)
        with self.assertRaisesRegex(ValueError, "overlapping circles"):
            check([candidate[1], *candidate[1:]])


if __name__ == "__main__":
    unittest.main()
