from pathlib import Path
import unittest

from refine import refine
from verify import check, read_circles


class ArchiveRefinementTests(unittest.TestCase):
    def setUp(self):
        self.parent = read_circles(Path(__file__).with_name("grown-circles.txt"))

    def test_refiner_starts_from_parent_and_keeps_a_valid_radius_sum(self):
        candidate = refine(self.parent, seed=1, budget=32)
        self.assertGreaterEqual(check(candidate), check(self.parent))
        self.assertEqual(refine(self.parent, seed=1, budget=32), candidate)
        self.assertEqual(refine(self.parent, seed=1, budget=0), self.parent)

    def test_rejects_an_invalid_archive_parent(self):
        invalid = [self.parent[1]] + self.parent[1:]
        with self.assertRaisesRegex(ValueError, "overlap"):
            refine(invalid, seed=1, budget=32)
        with self.assertRaisesRegex(ValueError, "expected"):
            refine(self.parent[:-1], seed=1, budget=32)
        x, y, radius = self.parent[0]
        oversized = [(x + 10, y, radius)] + self.parent[1:]
        with self.assertRaisesRegex(ValueError, "perimeter four"):
            refine(oversized, seed=1, budget=32)
