import unittest
from fractions import Fraction
from pathlib import Path

from verify import normalized_area


class TriangleTests(unittest.TestCase):
    def test_exact_score_and_affine_invariance(self):
        rows = Path(__file__).with_name("points.txt").read_text().splitlines()
        points = [tuple(map(Fraction, row.split())) for row in rows]
        expected = Fraction(504422057374594636888420448453, 16304873344104718091327257943260)
        self.assertEqual(normalized_area(points), expected)
        self.assertEqual(normalized_area([(3*y+2, x-y) for x,y in reversed(points)]), expected)

    def test_degenerate_configurations(self):
        with self.assertRaises(ValueError):
            normalized_area([(i, 2*i) for i in range(13)])
        with self.assertRaises(ValueError):
            normalized_area([(0, 0)] * 13)
        self.assertEqual(normalized_area([(i, 0) for i in range(12)] + [(0, 1)]), 0)
