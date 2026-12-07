from fractions import Fraction as F
from pathlib import Path
from random import Random
import unittest

from polish import search
from packing_kkt import GRID, propose
from seeded_search import certify_move
from verify import check, read_circles


class SquarePolishTests(unittest.TestCase):
    def test_clearance_step_closes_small_gap_at_a_wall(self):
        radius = F(1, 4) - F(1, 10**22)
        disk = F(1, 4), F(1, 2), radius
        trial = propose(disk[:2], [], (0, 1, 0, 1), Random(3), F(1, 10**21))
        self.assertGreater(certify_move(trial, disk, [], scale=GRID)[2], radius)

    def test_polish_preserves_exact_geometry_and_is_repeatable(self):
        root = Path(__file__).resolve().parents[2]
        parent = read_circles(root / "runs/repair/square-26-best.txt")
        candidate = search(parent, seed=1, budget=32)
        self.assertGreaterEqual(check(candidate), check(parent))
        self.assertEqual(search(parent, seed=1, budget=32), candidate)
        self.assertEqual(search(parent, seed=1, budget=0), parent)
