from fractions import Fraction as F
import unittest

from algebraic_bounds import sqrt_enclosure, sqrt_lower, surd_sign


class AlgebraicBoundsTests(unittest.TestCase):
    def test_exact_sign_and_cancellation_cases(self):
        for a, b, d, expected in ((0, 9, 0, 0), (4, -2, 4, 0),
                                  (-4, 2, 4, 0), (0, -1, 3, -1),
                                  (3, -2, 2, 1), (4, -3, 2, -1),
                                  (-3, 2, 2, -1), (-4, 3, 2, 1),
                                  (F(1, 2), F(-2, 3), F(9, 16), 0)):
            with self.subTest(a=a, b=b, radicand=d):
                self.assertEqual(surd_sign(a, b, d), expected)

    def test_root_grid_encloses_and_rounds_outward(self):
        for value, grid in ((0, 1), (9, 8), (2, 10**18), (F(1, 2), 37),
                            (F(9, 16), 4), (F(9, 16), 3)):
            with self.subTest(value=value, grid=grid):
                lower, upper = sqrt_enclosure(value, grid)
                self.assertEqual(lower, sqrt_lower(value, grid))
                self.assertLessEqual(lower**2, value)
                self.assertGreaterEqual(upper**2, value)
                self.assertGreater((lower + F(1, grid))**2, value)
                self.assertEqual(upper - lower, 0 if lower**2 == value else F(1, grid))

    def test_bad_radicand_and_grid(self):
        with self.assertRaises(ValueError):
            surd_sign(1, 1, -1)
        with self.assertRaises(ValueError):
            sqrt_enclosure(-2, 10)
        with self.assertRaises(ValueError):
            sqrt_lower(1, 0)


if __name__ == "__main__":
    unittest.main()
