from fractions import Fraction
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from milp_search import candidate_frames
import multires_search
import packing_levels
from verify import check, read_circles, semiperimeter

ROOT = Path(__file__).resolve().parents[2]


class RectangleContinuationTests(TestCase):
    def test_exact_cluster_replay_with_aspect_changes(self):
        parent = read_circles(ROOT / "runs/sdp/rectangle-21-best.txt")
        frame_spans = set()

        def observed_frames(disks, fixed, limit):
            for left, right, bottom, top in candidate_frames(disks, fixed, limit):
                self.assertEqual((right-left) + (top-bottom), 2)
                self.assertTrue(all(left <= x-r and x+r <= right and
                                    bottom <= y-r and y+r <= top for x, y, r in fixed))
                frame_spans.add(right-left)
                yield left, right, bottom, top

        self.assertEqual(multires_search.search(parent, seed=1, budget=0), parent)
        with patch.object(multires_search, "candidate_frames", side_effect=observed_frames):
            with patch.object(packing_levels, "translated", wraps=packing_levels.translated) as move:
                candidate = multires_search.search(parent, seed=1, budget=24)
        self.assertTrue(any(len(call.args[1]) > 1 for call in move.call_args_list))
        self.assertGreater(len(frame_spans), 1)
        self.assertLessEqual(semiperimeter(candidate), 2)
        self.assertEqual(check(candidate) - check(parent),
                         Fraction("10010212357962966916997127601012179289/"
                                  "1000000000000000000000000000000000000000000000000"))
