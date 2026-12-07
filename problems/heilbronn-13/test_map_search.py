from fractions import Fraction
from pathlib import Path
import unittest
from unittest.mock import patch

import map_search
from map_search import crossing, polish_step, search
from verify import normalized_area, read_points


class HeilbronnMapSearchTests(unittest.TestCase):
    def test_area_pair_has_exact_rational_maximin_crossing(self):
        points = ((0, 0), (1, 0), (0, 2), (1, 3))
        direction = ((0, 0), (0, 0), (0, 2), (0, -2))
        step = polish_step(points, direction, ((0, 1, 2), (0, 1, 3)), (0, 1, 3, 2))
        self.assertEqual(step, Fraction(1, 4))

        root = crossing((0, 0, 2), (1, 0, 0))
        self.assertLessEqual(2 * root.lower**2, 1)
        self.assertGreaterEqual(2 * root.upper**2, 1)
        self.assertIsNone(crossing((2, 0, 2), (1, 0, 0)))

    def test_pinned_gain_replays_and_degenerate_parent_is_rejected(self):
        path = Path(__file__).resolve().parents[2] / "runs/cma/heilbronn-13-best.txt"
        parent = read_points(path)
        with patch.object(map_search, "enclose_root", wraps=map_search.enclose_root) as roots:
            candidate = search(parent, seed=1, budget=16)
        self.assertGreater(roots.call_count, 0)
        self.assertGreater(normalized_area(candidate), normalized_area(parent))
        self.assertEqual(search(parent, seed=1, budget=16), candidate)
        self.assertIs(search(parent, seed=1, budget=0), parent)
        with self.assertRaisesRegex(ValueError, "degenerate triangle|collinear"):
            search([(i, 0) for i in range(13)], seed=1, budget=16)


if __name__ == "__main__":
    unittest.main()
