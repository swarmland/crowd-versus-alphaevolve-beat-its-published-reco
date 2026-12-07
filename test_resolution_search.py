from fractions import Fraction as F
import unittest

from resolution_search import Level, run_levels


class ResolutionSearchTests(unittest.TestCase):
    def test_finer_levels_unlock_distinct_certified_improvement(self):
        def propose(previous, scale):
            return previous + scale

        def certify(value):
            return value if 0 <= value <= F(3, 8) else None

        scales = (F(1, 2), F(1, 4), F(1, 8))
        result = run_levels(F(0), scales, budget=6, propose=propose,
                            certify=certify, maximize=True)
        self.assertEqual(result.witness, F(3, 8))
        self.assertEqual(result.levels, (Level(F(1, 2), 2, 0, F(0)),
                                         Level(F(1, 4), 2, 1, F(1, 4)),
                                         Level(F(1, 8), 2, 1, F(3, 8))))
        self.assertEqual(result, run_levels(F(0), scales, budget=6, propose=propose,
                                            certify=certify, maximize=True))

    def test_remainder_targets_fine_levels_and_failures_count(self):
        scales = (1, F(1, 2), F(1, 3))
        tried = []

        def propose(incumbent, scale):
            tried.append((incumbent, scale))
            return None

        search = run_levels("parent", scales, budget=2, propose=propose,
                            certify=lambda _: F(7), maximize=False)
        self.assertEqual(tried, [("parent", F(1, 2)), ("parent", F(1, 3))])
        self.assertEqual(search.witness, "parent")
        self.assertEqual(sum(level.proposals for level in search.levels), 2)

    def test_minimization_strict_improvement_ties_and_zero_budget(self):
        data = iter(((2, "tie"), (1, "winner"), (1, "later tie")))
        result = run_levels((2, "parent"), (2, 1), budget=3,
                            propose=lambda *_: next(data), certify=lambda x: x[0],
                            maximize=False)
        self.assertEqual(result.witness, (1, "winner"))
        self.assertEqual(result.score, 1)
        self.assertEqual(sum(level.accepted for level in result.levels), 1)
        no_steps = run_levels(3, (2, 1), budget=0, propose=lambda *_: self.fail(),
                              certify=lambda x: x, maximize=True)
        self.assertEqual(no_steps.witness, 3)
        self.assertEqual(sum(level.proposals for level in no_steps.levels), 0)

    def test_bad_schedule_or_invalid_parent(self):
        for levels, budget in (((), 1), ((1, 1), 1), ((1, 2), 1), ((1, 0), 1), ((1,), -1)):
            with self.subTest(levels=levels, budget=budget), self.assertRaises(ValueError):
                run_levels(0, levels, budget=budget, propose=lambda x, _: x,
                           certify=lambda x: x, maximize=True)
        with self.assertRaisesRegex(ValueError, "initial witness"):
            run_levels(0, (1,), budget=1, propose=lambda x, _: x,
                       certify=lambda _: None, maximize=True)


if __name__ == "__main__":
    unittest.main()
