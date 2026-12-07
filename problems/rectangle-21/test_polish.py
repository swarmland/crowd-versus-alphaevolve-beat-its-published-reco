from fractions import Fraction as F
from pathlib import Path
from random import Random
import unittest

from hybrid import perimeter_four_frame
from polish import search
from packing_kkt import GRID, propose
from seeded_search import certify_move
from verify import check, read_circles


class RectanglePolishTests(unittest.TestCase):
    def test_polish_step_respects_the_perimeter_gate(self):
        disk = F(1, 4), F(1, 2), F(1, 8)
        neighbor = F(3, 4), F(1, 2), F(1, 8)
        frame = perimeter_four_frame([disk, neighbor])
        trial = propose(disk[:2], [neighbor], frame, Random(3), F(1, 10**20))
        self.assertGreater(certify_move(trial, disk, [neighbor], scale=GRID)[2], disk[2])
        self.assertEqual(certify_move((-10, 0, F(1, 2)), disk, [neighbor], scale=GRID), disk)

    def test_pinned_parent_is_exact_and_run_is_repeatable(self):
        root = Path(__file__).resolve().parents[2]
        parent = read_circles(root / "runs/repair/rectangle-21-best.txt")
        candidate = search(parent, seed=1, budget=32)
        self.assertGreaterEqual(check(candidate), check(parent))
        self.assertEqual(search(parent, seed=1, budget=32), candidate)
        self.assertEqual(search(parent, seed=1, budget=0), parent)
