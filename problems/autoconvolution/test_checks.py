import unittest
from fractions import Fraction

from verify import score


class ConvolutionTests(unittest.TestCase):
    def test_one_bin(self):
        self.assertEqual(score([7]), 2)

    def test_negative_peak_and_symmetries(self):
        # The unique coefficient with greatest magnitude is negative.
        witness = [-3, -2, 3]
        self.assertEqual(score(witness), 21)
        self.assertEqual(score(witness[::-1]), 21)
        self.assertEqual(score([Fraction(-3*x, 7) for x in witness]), 21)

    def test_zero_mass(self):
        for heights in ([], [1, -1]):
            with self.assertRaises(ValueError):
                score(heights)
