from fractions import Fraction as F
from pathlib import Path
import unittest
from unittest.mock import patch

from map_search import search
import packing_map
from verify import check, read_circles


class SquareMapSearchTests(unittest.TestCase):
    def test_exact_pair_contact_and_wall_bound(self):
        with patch.object(packing_map, "enclose_root", wraps=packing_map.enclose_root) as roots:
            radius, contacts = packing_map.disk_clearance(
                F(1), F(1), [(F(2), F(2), F(1, 4))], (0, 4, -1, 4))
        self.assertEqual(roots.call_count, 0)
        self.assertEqual((radius, contacts), (1, (0, 1)))

        with patch.object(packing_map, "enclose_root", wraps=packing_map.enclose_root) as roots:
            radius, contacts = packing_map.disk_clearance(
                F(1), F(1), [(F(2), F(2), F(1, 4))], (-1, 4, -1, 4))
        self.assertEqual(roots.call_count, 1)
        self.assertEqual(contacts, (1, 0))
        squared_contact = (radius + F(1, 4))**2
        self.assertLessEqual(squared_contact, 2)
        self.assertLess(2 - squared_contact, F(1, 10**28))

    def test_exact_radius_gain_and_replay(self):
        parent_path = Path(__file__).resolve().parents[2] / "runs/cma/square-26-best.txt"
        parent = read_circles(parent_path)
        result = search(parent, seed=1, budget=24)
        self.assertGreater(check(result), check(parent))
        self.assertEqual(search(parent, seed=1, budget=24), result)
        self.assertIs(search(parent, seed=1, budget=0), parent)
        with self.assertRaisesRegex(ValueError, "overlapping circles"):
            check([result[1], *result[1:]])


if __name__ == "__main__":
    unittest.main()
