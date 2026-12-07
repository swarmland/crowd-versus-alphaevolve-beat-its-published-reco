import unittest
from fractions import Fraction
from pathlib import Path

from compare import compare, radix_score
from verify import score


class RadixTests(unittest.TestCase):
    def test_signed_digits_and_common_denominator(self):
        for heights in ([2, -7, 3], [0, -4, 0], [Fraction(-1, 7), Fraction(2, 3)]):
            self.assertEqual(radix_score(heights), score(heights))

    def test_zero_mass(self):
        with self.assertRaises(ValueError):
            radix_score([1, -1])

    def test_tie(self):
        baseline = Path(__file__).with_name("heights.txt")
        with self.assertRaisesRegex(ValueError, "strictly improve"):
            compare(baseline, baseline)
