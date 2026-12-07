from fractions import Fraction as F
from pathlib import Path
import unittest

from seeded_search import certify_move, search
from verify import check, read_circles


class SeededSearchTests(unittest.TestCase):
    def test_certificate_rejects_rounded_overlap_and_wall_violation(self):
        disk = F(1, 4), F(1, 2), F(1, 8)
        neighbor = F(3, 4), F(1, 2), F(1, 4)
        self.assertEqual(certify_move((0.25, 0.5, 0.250000000001), disk, [neighbor]), disk)
        self.assertEqual(certify_move((0.26, 0.5, 0.245), disk, [neighbor]), disk)
        self.assertEqual(certify_move((0.24, 0.5, 0.24), disk, [neighbor]),
                         (F(6, 25), F(1, 2), F(6, 25)))

    def test_fixed_seed_improves_starting_witness(self):
        source = Path(__file__).with_name("grown-circles.txt")
        start = read_circles(source)
        candidate = search(start, seed=1, budget=128)
        self.assertGreater(check(candidate), check(start))
        self.assertEqual(search(start, seed=1, budget=128), candidate)
        self.assertEqual(search(start, seed=1, budget=0), start)
