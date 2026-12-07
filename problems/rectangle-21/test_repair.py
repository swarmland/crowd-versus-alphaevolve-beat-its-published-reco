from pathlib import Path
from random import Random
import unittest

from hybrid import search
from packing_repair import repair_packing, shrink_cluster
from verify import check, read_circles


class RectangleRepairTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[2]
        self.parent = read_circles(root / "runs/hybrid/rectangle-21-best.txt")

    def test_shrinking_preserves_feasibility_without_mutating_parent(self):
        original = self.parent.copy()
        scratch, focus = shrink_cluster(self.parent, Random(3))
        self.assertEqual(self.parent, original)
        self.assertEqual(len(focus), 2)
        self.assertLess(check(scratch), check(self.parent))

    def test_rejected_repair_does_not_replace_parent(self):
        def incomplete(scratch, seed, budget, **kwargs):
            return scratch

        def overlap(scratch, seed, budget, **kwargs):
            return [scratch[1]] + scratch[1:]

        def oversized(scratch, seed, budget, **kwargs):
            x, y, radius = scratch[0]
            return [(x + 10, y, radius)] + scratch[1:]

        for propose in (incomplete, overlap, oversized):
            self.assertEqual(repair_packing(self.parent, 1, 32, propose, check), self.parent)

    def test_real_search_is_repeatable_and_retains_exact_feasibility(self):
        candidate = repair_packing(self.parent, 1, 128, search, check)
        self.assertGreater(check(candidate), check(self.parent))
        self.assertEqual(repair_packing(self.parent, 1, 128, search, check), candidate)
