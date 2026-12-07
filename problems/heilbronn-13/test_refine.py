from pathlib import Path
import unittest

from refine import refine
from verify import normalized_area, read_points


class ArchiveRefinementTests(unittest.TestCase):
    def test_refine_only_keeps_a_valid_equal_or_better_score(self):
        parent = read_points(Path(__file__).with_name("improved-points.txt"))
        candidate = refine(parent, seed=3, budget=32)
        self.assertGreaterEqual(normalized_area(candidate), normalized_area(parent))
        self.assertEqual(refine(parent, seed=3, budget=32), candidate)
        self.assertEqual(refine(parent, seed=3, budget=0), parent)

    def test_degenerate_archive_parents_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "degenerate triangle"):
            refine([(i, 0) for i in range(12)] + [(0, 1)], seed=1, budget=32)
        with self.assertRaisesRegex(ValueError, "collinear"):
            refine([(i, 2 * i) for i in range(13)], seed=1, budget=32)
        with self.assertRaisesRegex(ValueError, "distinct planar points"):
            refine([(0, 0)] * 13, seed=1, budget=32)
