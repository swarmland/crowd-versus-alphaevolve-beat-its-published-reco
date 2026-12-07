from fractions import Fraction as F
from pathlib import Path
import unittest
from unittest.mock import patch

import contact_homotopy
import milp_search
from verify import normalized_area, read_points


class HeilbronnMilpSearchTests(unittest.TestCase):
    def test_continued_pair_resolves_a_quadratic_gap(self):
        contact = contact_homotopy.continue_intersection((0, 2, 1), (1, 0, 0))
        self.assertTrue(F(2, 5) < contact < F(1, 2))
        self.assertLess(abs(contact**2 + 2 * contact - 1), F(1, 10**35))
        self.assertIsNone(contact_homotopy.continue_intersection((2, 0, 1), (1, 0, 0)))

    def test_ray_and_homotopy_paths_improve_exact_parent(self):
        path = Path(__file__).resolve().parents[2] / "runs/map/heilbronn-13-best.txt"
        parent = read_points(path)
        with patch.object(milp_search, "select", wraps=milp_search.select) as models:
            with patch.object(contact_homotopy, "track_contact",
                              wraps=contact_homotopy.track_contact) as roots:
                candidate = milp_search.search(parent, seed=1, budget=16)
        self.assertEqual(models.call_count, 16)
        self.assertTrue(all(len(call.args[0]) == 4 for call in models.call_args_list))
        self.assertGreater(roots.call_count, 0)
        self.assertGreater(normalized_area(candidate), normalized_area(parent))
        self.assertEqual(milp_search.search(parent, seed=1, budget=16), candidate)
        with self.assertRaisesRegex(ValueError, "collinear"):
            milp_search.search([(i, 0) for i in range(13)], seed=1, budget=16)


if __name__ == "__main__":
    unittest.main()
