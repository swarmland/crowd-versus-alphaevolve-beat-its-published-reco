from fractions import Fraction as F
from pathlib import Path
import unittest
from unittest.mock import patch

from milp_search import candidate_frames, search
import packing_milp
from verify import check, read_circles, semiperimeter


class RectangleMilpSearchTests(unittest.TestCase):
    def test_aspect_choices_have_exact_perimeter_and_fit_fixed_disks(self):
        fixed = [(0, 0, F(1, 5)), (F(2, 5), 0, F(1, 5))]
        disks = fixed + [(F(3, 5), F(1, 2), F(1, 10))]
        frames = list(candidate_frames(disks, fixed, F(1, 10)))
        self.assertEqual(len({right - left for left, right, _, _ in frames}), 3)
        for left, right, bottom, top in frames:
            self.assertEqual(right - left + top - bottom, 2)
            for x, y, radius in fixed:
                self.assertLessEqual(radius, min(x-left, right-x, y-bottom, top-y))

    def test_exact_gain_from_multiple_frames_and_contact_corrections(self):
        path = Path(__file__).resolve().parents[2] / "runs/map/rectangle-21-best.txt"
        parent = read_circles(path)
        with patch.object(packing_milp, "select", wraps=packing_milp.select) as models:
            with patch.object(packing_milp, "track_contact",
                              wraps=packing_milp.track_contact) as roots:
                candidate = search(parent, seed=1, budget=16)
        self.assertGreater(roots.call_count, 0)
        self.assertGreater(max(len(call.args[0]) for call in models.call_args_list), 8)
        self.assertEqual(search(parent, seed=1, budget=16), candidate)
        self.assertGreater(check(candidate), check(parent))
        self.assertLessEqual(semiperimeter(candidate), 2)
        with self.assertRaisesRegex(ValueError, "exceeds perimeter four"):
            check([(5, 5, candidate[0][2]), *candidate[1:]])


if __name__ == "__main__":
    unittest.main()
