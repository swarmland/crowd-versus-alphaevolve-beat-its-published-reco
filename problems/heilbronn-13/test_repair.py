from math import lcm
from pathlib import Path
from random import Random
import unittest

from hybrid import SCALE, coordinate_span
from repair import perturb, repair
from verify import normalized_area, read_points


class HeilbronnRepairTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[2]
        self.parent = read_points(root / "runs/hybrid/heilbronn-13-best.txt")

    def test_perturb_changes_two_vertices_without_changing_parent(self):
        before = self.parent.copy()
        scratch = perturb(self.parent, Random(3), coordinate_span(self.parent))
        self.assertEqual(sum(a != b for a, b in zip(scratch, self.parent)), 2)
        self.assertEqual(self.parent, before)

    def test_repair_does_not_regress_or_accept_degenerate_parent(self):
        candidate = repair(self.parent, seed=1, budget=128)
        self.assertGreater(normalized_area(candidate), normalized_area(self.parent))
        span = coordinate_span(self.parent)
        denominator = lcm(span.denominator*SCALE, *(n.denominator for p in self.parent for n in p))
        self.assertTrue(all(denominator % n.denominator == 0 for p in candidate for n in p))
        self.assertEqual(repair(self.parent, seed=1, budget=128), candidate)
        self.assertEqual(repair(self.parent, seed=1, budget=0), self.parent)
        with self.assertRaisesRegex(ValueError, "degenerate triangle"):
            repair([(i, 0) for i in range(12)] + [(0, 1)], seed=1, budget=128)
