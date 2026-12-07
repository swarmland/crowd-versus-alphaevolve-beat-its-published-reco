from fractions import Fraction
from unittest import TestCase
from importlib.util import find_spec

from neighborhood_search import pair_residuals, search_batches


class NeighborhoodTests(TestCase):
    def test_stable_ties_certification_and_budget(self):
        sequence = iter((None, -2, 7, -1, 6, 15, 5))
        observed = []
        def certify(value):
            observed.append(value)
            return Fraction(value, 3) if 0 <= value < 10 else None
        result = search_batches(2, seed=99, budget=7, batch_size=3, shortlist=2,
                                propose=lambda *_: next(sequence), estimate=lambda batch: [1]*len(batch),
                                certify=certify, maximize=True)
        self.assertEqual(observed, [2, -2, 7, -1, 6, 5])
        self.assertEqual((result.witness, result.proposals, result.shortlisted, result.accepted),
                         (7, 7, 5, 1))

    def test_minimization_and_reject_approximate_certification(self):
        kwargs=dict(seed=1,budget=3,batch_size=2,shortlist=1,propose=lambda *_: 1,
                    estimate=lambda batch: batch,maximize=False)
        self.assertEqual(search_batches(2, certify=Fraction, **kwargs).score, 1)
        with self.assertRaisesRegex(ValueError, "integers or fractions"):
            search_batches(2, certify=float, **kwargs)

    def test_scalar_and_optional_vectorized_proposal_residuals(self):
        batch = (((0, 0, 1), (2, 0, 1), (0, 4, 1)),
                 ((0, 0, 1), (1, 0, 1), (0, 4, 1)),
                 ((0, 0, 1), (3, 0, 1), (0, 4, 1)))
        expected = (0, -3, 5)
        self.assertEqual(pair_residuals(batch), expected)
        if find_spec("numpy") is not None:
            self.assertEqual(pair_residuals(batch, vectorized=True), expected)
