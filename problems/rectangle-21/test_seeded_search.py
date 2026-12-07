from fractions import Fraction as F
from pathlib import Path
import unittest

from seeded_search import certify_move, search
from verify import check, read_circles


class SeededSearchTests(unittest.TestCase):
    def test_exact_recheck_rejects_perimeter_and_intersections(self):
        disk = F(0), F(0), F(1, 10)
        neighbor = F(1, 2), F(0), F(1, 10)
        self.assertEqual(certify_move((-1.4, 0, 0.3), disk, [neighbor]), disk)
        self.assertEqual(certify_move((0.4, 0, 0.2), disk, [neighbor]), disk)
        self.assertEqual(certify_move((0, 0, 0.2), disk, [neighbor]), (F(0), F(0), F(1, 5)))

    def test_fixed_seed_improves_starting_witness(self):
        start = read_circles(Path(__file__).with_name("grown-circles.txt"))
        candidate = search(start, seed=1, budget=128)
        self.assertGreater(check(candidate), check(start))
        self.assertEqual(search(start, seed=1, budget=128), candidate)
        self.assertEqual(search(start, seed=1, budget=0), start)
