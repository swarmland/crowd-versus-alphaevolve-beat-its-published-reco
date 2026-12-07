from fractions import Fraction as F
import unittest

from rational_polish import PolishedStep, polish


class RationalPolishTests(unittest.TestCase):
    def test_known_optimum_in_both_objective_directions(self):
        for maximize, sign in ((True, 1), (False, -1)):
            with self.subTest(maximize=maximize):
                def value(step):
                    return sign * (1 - (step - F(3, 8))**2)

                result = polish(value, 0, 1, maximize=maximize, budget=16)
                self.assertEqual(result.step, F(3, 8))
                self.assertEqual(result.score, sign)
                self.assertEqual(result, polish(value, 0, 1, maximize=maximize, budget=16))

    def test_exact_subprecision_comparisons_and_tie_precedence(self):
        tiny = F(1, 10**50)
        anchor = F(3, 8)
        candidate = F(1, 4)

        def value(t):
            return 2 + tiny if t in (candidate, F(3, 4)) else F(2)

        best = polish(value, 0, 1, initial=anchor, proposals=(candidate, F(3, 4)),
                      maximize=True)
        self.assertEqual((best.step, best.score), (candidate, 2 + tiny))
        tied = polish(lambda _: F(2), 0, 1, initial=anchor, maximize=True)
        self.assertEqual((tied.step, tied.score), (anchor, 2))

    def test_rejected_steps_count_and_never_escape_the_bounds(self):
        calls = []

        def score(t):
            calls.append(t)
            return t if t <= F(3, 4) else None

        result = polish(score, 0, 1, proposals=(1, 1, 0), maximize=True, budget=5)
        self.assertEqual(calls, [0, 1, F(1, 2), F(1, 4), F(3, 4)])
        self.assertEqual(result, PolishedStep(F(3, 4), F(3, 4), 5))

    def test_invalid_steps_and_exhausted_budget(self):
        self.assertEqual(polish(lambda x: x, 0, 1, budget=1, maximize=True),
                         PolishedStep(F(0), F(0), 1))
        with self.assertRaisesRegex(ValueError, "inside"):
            polish(lambda t: t, 0, 1, proposals=(2,), maximize=True)
        with self.assertRaisesRegex(ValueError, "initial"):
            polish(lambda _: None, 0, 1, maximize=True)
        with self.assertRaisesRegex(ValueError, "budget"):
            polish(lambda t: t, 0, 1, budget=0, maximize=True)


if __name__ == "__main__":
    unittest.main()
