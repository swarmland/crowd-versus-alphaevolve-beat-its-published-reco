"""Exercise exact MAP-Elites admission separately from project certificates."""

import unittest
from fractions import Fraction

from map_elites import search


class MapElitesTests(unittest.TestCase):
    def test_exact_admission_rejects_invalid_and_ties_for_both_directions(self):
        for maximize, sign in ((True, 1), (False, -1)):
            with self.subTest(maximize=maximize):
                generated = iter(((0, None, "invalid"), (0, sign, "tie"),
                                  (0, 2 * sign, "better"), (0, 0, "worse")))
                calls = []

                def certify(candidate):
                    calls.append(candidate)
                    _, value, _ = candidate
                    return None if value is None else Fraction(value)

                elites = search((0, sign, "parent"), describe=lambda c: (c[0],),
                               propose=lambda _parent, _rng: next(generated),
                               certify=certify, seed=3, budget=5, maximize=maximize,
                               pool_size=1)
                self.assertEqual(len(calls), 5)
                tied = search((0, sign, "parent"), describe=lambda c: (c[0],),
                              propose=lambda _parent, _rng: (0, sign, "tie"),
                              certify=certify, seed=3, budget=2, maximize=maximize)
                self.assertEqual(tied[0].candidate, (0, sign, "parent"))
                self.assertEqual(len(elites), 1)
                self.assertEqual(elites[0].candidate, (0, 2 * sign, "better"))
                self.assertEqual(elites[0].score, Fraction(2 * sign))

    def test_exploration_still_checks_cell_that_surrogate_undervalues(self):
        # Slot 0 explores cell 1 whose observed score is worse than cell 0.
        # Slot 1 uses the surrogate, favoring cell 0 despite its bad proposal.
        # Slot 2 explores the untried cell 2 despite its lower prediction.
        generated = iter(((0, 10), (1, 0), (0, -10), (1, 50), (0, 10), (2, 100)))
        trace = []

        def certify(candidate):
            trace.append(candidate)
            return Fraction(candidate[1])

        elites = search((0, 10), describe=lambda c: (c[0],),
                       propose=lambda _parent, _rng: next(generated),
                       certify=certify, seed=3, budget=4, maximize=True,
                       pool_size=2, explore_every=2)
        self.assertEqual(trace, [(0, 10), (1, 0), (0, -10), (2, 100)])
        self.assertEqual([elite.score for elite in elites], [10, 0, 100])

    def test_seed_reproduces_bounded_exact_trace(self):
        def run(seed):
            trace = []

            def certify(candidate):
                trace.append(candidate)
                return Fraction(candidate)

            elites = search(0, describe=lambda c: (c // 4,),
                           propose=lambda parent, rng: parent + rng.randint(-4, 4),
                           certify=certify, seed=seed, budget=17, maximize=True)
            return trace, elites

        trace, elites = run(7)
        self.assertEqual(len(trace), 17)
        self.assertEqual((trace, elites), run(7))
        self.assertNotEqual(trace, run(9)[0])

    def test_invalid_initial_certificate_and_empty_budget_fail(self):
        def run(budget):
            return search(0, describe=lambda c: (c,),
                          propose=lambda parent, _: parent, certify=lambda _: None,
                          seed=0, budget=budget, maximize=True)

        with self.assertRaisesRegex(ValueError, "initial candidate"):
            run(1)
        with self.assertRaisesRegex(ValueError, "positive"):
            run(0)
