from fractions import Fraction as F
from pathlib import Path
from random import Random
import unittest
from unittest.mock import patch

import packing_sdp
from milp_search import candidate_frames
from sdp_search import search
from verify import check, read_circles, semiperimeter


class RectangleSdpSearchTests(unittest.TestCase):
    def test_aspect_signs_choose_distinct_exact_perimeter_frames(self):
        fixed = [(0, 0, F(1, 5)), (F(2, 5), 0, F(1, 5))]
        current = (F(3, 5), F(1, 2), F(1, 10))
        limit = F(1, 10)
        frames = tuple(candidate_frames(fixed + [current], fixed, limit))
        with patch.object(packing_sdp, "contact_signs",
                          return_value=((1, 1, 1), (1, 1, -1))):
            moves = packing_sdp.rounded_moves(current, fixed, frames, limit, Random(0))
        self.assertEqual(len({right-left for (left, right, _, _), _ in moves}), 2)
        self.assertTrue(all(right-left+top-bottom == 2
                            for (left, right, bottom, top), _ in moves))

    def test_short_fixture_exact_margins_from_paper_and_source(self):
        root = Path(__file__).resolve().parents[2]
        source = read_circles(Path(__file__).with_name("circles.txt"))
        parent = read_circles(root / "runs/milp/rectangle-21-best.txt")
        candidate = search(parent, seed=1, budget=16)
        achieved = check(candidate)
        self.assertEqual(achieved - check(parent), F(
            "2296949757749911340641/5000000000000000000000000000000000000000"))
        self.assertEqual(achieved - F("2.3658"), F(
            "161752447926695696994873832142140641/5000000000000000000000000000000000000000"))
        self.assertEqual(achieved - check(source), F(
            "1085364111045696994873832142140641/5000000000000000000000000000000000000000"))
        self.assertLessEqual(semiperimeter(candidate), 2)
        self.assertEqual(search(parent, seed=1, budget=16), candidate)
        with self.assertRaisesRegex(ValueError, "exceeds perimeter four"):
            check([(5, 5, candidate[0][2]), *candidate[1:]])


if __name__ == "__main__":
    unittest.main()
