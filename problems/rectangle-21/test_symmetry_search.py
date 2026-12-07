from pathlib import Path
from random import Random
import unittest

from symmetry_search import search, symmetric
from verify import check, read_circles, semiperimeter


class RectangleSymmetryTests(unittest.TestCase):
    def test_signed_axis_seed_preserves_exact_score_and_perimeter(self):
        root = Path(__file__).resolve().parents[2]
        parent = read_circles(root / "runs/novelty/rectangle-21-best.txt")
        seeded = symmetric(parent, Random(1))
        self.assertEqual(check(seeded), check(parent))
        self.assertEqual(semiperimeter(seeded), semiperimeter(parent))

    def test_seeded_cma_active_search_is_reproducible_and_exact(self):
        root = Path(__file__).resolve().parents[2]
        parent = read_circles(root / "runs/novelty/rectangle-21-best.txt")
        candidate = search(parent, seed=1, budget=128)
        self.assertGreater(check(candidate), check(parent))
        self.assertEqual(search(parent, seed=1, budget=128), candidate)
        self.assertEqual(search(parent, seed=1, budget=0), parent)
