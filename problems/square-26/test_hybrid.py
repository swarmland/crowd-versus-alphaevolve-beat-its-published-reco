from fractions import Fraction as F
from pathlib import Path
from random import Random
import unittest

from hybrid import SCALE, search
from packing_lp import propose_disk
from seeded_search import certify_move
from verify import check, read_circles


class HybridSquareTests(unittest.TestCase):
    def test_lp_proposes_a_clearance_gain(self):
        disk = F(1, 5), F(1, 2), F(1, 5)
        proposal = propose_disk((0.2, 0.5), [], (0, 1, 0, 1), Random(3), 0.1, 2 / SCALE)
        accepted = certify_move(proposal, disk, [], scale=SCALE)
        self.assertGreater(accepted[2], disk[2])

    def test_exact_gate_rejects_overlap_and_wall_violation(self):
        disk = F(1, 4), F(1, 2), F(1, 8)
        neighbor = F(3, 4), F(1, 2), F(1, 4)
        self.assertEqual(certify_move((0.26, 0.5, 0.245), disk, [neighbor], scale=SCALE), disk)
        self.assertEqual(certify_move((0.25, 0.5, 0.250000001), disk, [neighbor], scale=SCALE), disk)

    def test_archive_run_improves_reproducibly(self):
        root = Path(__file__).resolve().parents[2]
        baseline = read_circles(root / "runs/evolution/square-26-best.txt")
        candidate = search(baseline, seed=1, budget=128)
        self.assertGreater(check(candidate), check(baseline))
        self.assertEqual(search(baseline, seed=1, budget=128), candidate)
