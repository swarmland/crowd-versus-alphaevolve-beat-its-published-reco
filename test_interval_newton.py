"""Check rational interval Newton enclosures independently of project geometry."""

from fractions import Fraction
import unittest

from interval_newton import RootBracket, enclose_root


class IntervalNewtonTests(unittest.TestCase):
    def test_exact_endpoint_and_midpoint(self):
        self.assertEqual(enclose_root((-3, 1), 3, 4), RootBracket(3, 3, 0, 0))
        self.assertEqual(enclose_root((-3, 1), 2, 4), RootBracket(3, 3, 0, 0))
        self.assertEqual(enclose_root((-3, 1), 1, 3), RootBracket(3, 3, 0, 0))

    def test_irrational_contact_contracts_by_interval_newton(self):
        for left, right, sign in ((1, 2, 1), (-2, -1, -1)):
            with self.subTest(bracket=(left, right)):
                result = enclose_root((-2, 0, 1), left, right)
                self.assertGreater(result.newton_steps, 0)
                self.assertLessEqual(result.upper - result.lower, Fraction(1, 10**12))
                self.assertGreaterEqual(result.lower, left)
                self.assertLessEqual(result.upper, right)
                self.assertLessEqual(sign * (result.lower**2 - 2), 0)
                self.assertGreaterEqual(sign * (result.upper**2 - 2), 0)
                self.assertEqual(result, enclose_root((-2, 0, 1), left, right))

    def test_derivative_including_zero_uses_bisection(self):
        result = enclose_root((-2, 0, 0, 1), -1, 4, steps=1)
        self.assertEqual(result, RootBracket(-1, Fraction(3, 2), 0, 1))
        self.assertLessEqual(result.lower**3, 2)
        self.assertGreaterEqual(result.upper**3, 2)

    def test_budget_and_bad_brackets(self):
        self.assertEqual(enclose_root((-2, 0, 1), 1, 2, steps=0),
                         RootBracket(1, 2, 0, 0))
        for polynomial, lower, upper in (((-2, 0, 1), 2, 3),
                                         ((-2, 0, 1), 2, 1),
                                         ((), 0, 1)):
            with self.subTest(bracket=(lower, upper)), self.assertRaises(ValueError):
                enclose_root(polynomial, lower, upper)


if __name__ == "__main__":
    unittest.main()
