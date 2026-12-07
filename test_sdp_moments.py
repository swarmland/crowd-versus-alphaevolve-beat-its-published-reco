from math import fsum
from random import Random
import unittest

from sdp_moments import fit, rounded_signs


class MomentRoundingTests(unittest.TestCase):
    def test_correlated_and_opposed_rounds_match_two_variable_objectives(self):
        for preferred in (1, -1):
            with self.subTest(preferred=preferred):
                moment = fit(((0, preferred), (preferred, 0)), seed=7, sweeps=2)
                gram = moment.gram()
                self.assertAlmostEqual(gram[0][1], preferred)
                self.assertAlmostEqual(moment.objective, 2)
                draws = rounded_signs(moment, seed=9, rounds=32)
                self.assertTrue(all(left * right == preferred for left, right in draws))
                self.assertEqual(rounded_signs(moment, seed=9, rounds=32), draws)
                self.assertEqual(rounded_signs(moment, seed=9, rounds=0), ())

    def test_psd_factor_and_objective_progress(self):
        matrix = ((0, -1, -1), (-1, 0, -1), (-1, -1, 0))
        moment = fit(matrix, seed=18, sweeps=12)
        self.assertEqual(moment, fit(matrix, seed=18, sweeps=12))
        self.assertGreater(moment.objective, moment.initial_objective)
        gram = moment.gram()
        self.assertTrue(all(abs(gram[i][i] - 1) < 1e-12 for i in range(3)))
        rng = Random(19)
        for _ in range(10):
            probe = [rng.randint(-9, 9) for _ in gram]
            objective = fsum(a*b*gram[i][j] for i, a in enumerate(probe)
                             for j, b in enumerate(probe))
            self.assertGreaterEqual(objective, -1e-10)

    def test_caps_and_invalid_matrices(self):
        for invalid in ((), ((0, 1), (0, 0)), ((0, float("nan")), (float("nan"), 0)),
                        ((0, 1), (1,)), ((1,),) * 65):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                fit(invalid, seed=0)
        with self.assertRaises(ValueError):
            fit(((0,),), seed=0, sweeps=65)
        with self.assertRaises(ValueError):
            fit(((0,),), seed=0, rank=0)
        with self.assertRaises(ValueError):
            rounded_signs(fit(((0,),), seed=0), seed=0, rounds=257)


if __name__ == "__main__":
    unittest.main()
