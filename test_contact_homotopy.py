from fractions import Fraction as F
import unittest

from contact_homotopy import track_contact


class ContactHomotopyTests(unittest.TestCase):
    def test_tracks_nonlinear_irrational_root_with_exact_residual(self):
        answer = track_contact((-1, 1, 1), 0, 2)
        self.assertEqual(answer.parameter, 1)
        self.assertGreater(answer.corrections, 0)
        self.assertTrue(F(3, 5) < answer.step < F(2, 3))
        self.assertEqual(answer.residual, abs(answer.step**2 + answer.step - 1))
        self.assertLess(answer.residual, F(1, 10**35))
        self.assertEqual(answer, track_contact((-1, 1, 1), 0, 2))

    def test_affine_root_at_closed_fence(self):
        answer = track_contact((6, -3), 2, 2)
        self.assertEqual((answer.step, answer.parameter, answer.residual), (2, 1, 0))
        self.assertEqual(answer.corrections, 0)

    def test_work_limit_and_unresolved_real_path(self):
        low_budget = track_contact((-1, 1, 1), 0, 2, stages=1, corrections=0)
        self.assertEqual((low_budget.parameter, low_budget.corrections, low_budget.attempts),
                         (0, 0, 1))
        self.assertEqual(low_budget.residual, 1)
        singular = track_contact((-1, 1, -1), 0, 2, stages=5, corrections=4)
        self.assertLess(singular.parameter, 1)
        self.assertTrue(0 <= singular.step <= 2)
        self.assertLessEqual(singular.attempts, 5)
        self.assertLessEqual(singular.corrections, 20)
        self.assertEqual(singular.residual, abs(-1 + singular.step - singular.step**2))

    def test_rejects_bad_initial_model_or_bounds(self):
        for polynomial, lo, hi in (((-1,), 0, 2), ((-1, 0, 1), 0, 2),
                                   ((-1, 1, 1), 2, 3), ((-1, 1, 1), 1, 0)):
            with self.subTest(polynomial=polynomial, bounds=(lo, hi)), self.assertRaises(ValueError):
                track_contact(polynomial, lo, hi)


if __name__ == "__main__":
    unittest.main()
