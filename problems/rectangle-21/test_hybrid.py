from fractions import Fraction as F
from pathlib import Path
import unittest

from hybrid import SCALE, perimeter_four_frame, search
from seeded_search import certify_move
from verify import check, read_circles


class HybridRectangleTests(unittest.TestCase):
    def test_frame_has_exact_perimeter_four_and_contains_each_disk(self):
        disks = [(F(0), F(0), F(1, 10)), (F(1, 2), F(0), F(1, 10))]
        left, right, bottom, top = perimeter_four_frame(disks)
        self.assertEqual((right-left)+(top-bottom), 2)
        for x, y, r in disks:
            self.assertGreaterEqual(min(x-left, right-x, y-bottom, top-y), r)

    def test_quantized_perimeter_and_overlap_rejection(self):
        disk = F(0), F(0), F(1, 10)
        neighbor = F(1, 2), F(0), F(1, 10)
        self.assertEqual(certify_move((-1.4, 0, 0.3), disk, [neighbor], scale=SCALE), disk)
        self.assertEqual(certify_move((0.4, 0, 0.2), disk, [neighbor], scale=SCALE), disk)

    def test_archive_run_improves_reproducibly(self):
        root = Path(__file__).resolve().parents[2]
        baseline = read_circles(root / "runs/evolution/rectangle-21-best.txt")
        candidate = search(baseline, seed=1, budget=128)
        self.assertGreater(check(candidate), check(baseline))
        self.assertEqual(search(baseline, seed=1, budget=128), candidate)
