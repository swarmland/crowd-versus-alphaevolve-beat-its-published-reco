from pathlib import Path
import unittest

from seeded_search import PROPOSAL_SCALE, certify_move, search
from verify import normalized_area, read_points


class SeededSearchTests(unittest.TestCase):
    def test_rounding_a_duplicate_or_tie_cannot_change_the_candidate(self):
        scale = PROPOSAL_SCALE
        points = [(i * scale, i * i * scale) for i in range(13)]
        original = points.copy()
        exact = normalized_area(points)
        self.assertEqual(certify_move(points, 0, (1.0, 1.0), scale, exact), exact)
        self.assertEqual(points, original)
        self.assertEqual(certify_move(points, 0, (0.0, 0.0), scale, exact), exact)
        self.assertEqual(points, original)

    def test_reproducible_seed_keeps_or_improves_exact_area(self):
        source = Path(__file__).with_name("improved-points.txt")
        start = read_points(source)
        candidate = search(start, seed=1, budget=128)
        self.assertGreaterEqual(normalized_area(candidate), normalized_area(start))
        self.assertEqual(search(start, seed=1, budget=128), candidate)
        self.assertEqual(search(start, seed=1, budget=0), start)
