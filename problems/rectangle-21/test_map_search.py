from fractions import Fraction as F
from pathlib import Path
import unittest
from unittest.mock import patch

from hybrid import perimeter_four_frame
from map_search import aspect_cell, search
import packing_map
from verify import check, read_circles, semiperimeter


class RectangleMapSearchTests(unittest.TestCase):
    def test_aspect_depends_on_orientation_at_exact_perimeter(self):
        disks = [(F(0), F(0), F(1, 4)), (F(1), F(0), F(1, 4))]
        left, right, bottom, top = perimeter_four_frame(disks)
        self.assertEqual(right - left + top - bottom, 2)
        self.assertNotEqual(aspect_cell(disks),
                            aspect_cell([(y, x, r) for x, y, r in disks]))

    def test_seeded_gain_runs_pair_solver_and_preserves_perimeter(self):
        path = Path(__file__).resolve().parents[2] / "runs/cma/rectangle-21-best.txt"
        parent = read_circles(path)
        with patch.object(packing_map, "enclose_root", wraps=packing_map.enclose_root) as roots:
            candidate = search(parent, seed=1, budget=24)
        self.assertGreater(roots.call_count, 0)
        self.assertGreater(check(candidate), check(parent))
        self.assertLessEqual(semiperimeter(candidate), 2)
        self.assertEqual(search(parent, seed=1, budget=24), candidate)
        self.assertIs(search(parent, seed=1, budget=0), parent)
        with self.assertRaisesRegex(ValueError, "exceeds perimeter four"):
            check([(5, 5, candidate[0][2]), *candidate[1:]])


if __name__ == "__main__":
    unittest.main()
