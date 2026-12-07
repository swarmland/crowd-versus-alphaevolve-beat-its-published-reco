from fractions import Fraction as F
from unittest import TestCase

from root_isolation import isolate_roots


class RootIsolationTests(TestCase):
    def test_closed_endpoints_and_even_multiplicity(self):
        # (x+1)(x-1)^2
        self.assertEqual(
            [
                (r.lower, r.upper, r.multiplicity)
                for r in isolate_roots((1, -1, -1, 1), -1, 1)
            ],
            [(F(-1), F(-1), 1), (F(1), F(1), 2)],
        )
        self.assertEqual(isolate_roots((0, 0, 1), 0, 0)[0].multiplicity, 2)

    def test_distinct_irrational_and_rational_roots(self):
        roots = isolate_roots((2, 0, -3, 0, 1), -2, 2, bits=32)
        self.assertEqual(len(roots), 4)
        self.assertEqual((roots[1].lower, roots[2].upper), (-1, 1))
        self.assertTrue(all(root.multiplicity == 1 for root in roots))
        self.assertLess(roots[0].upper ** 2, 2)
        self.assertGreater(roots[0].lower ** 2, 2)
        self.assertLessEqual(roots[3].upper - roots[3].lower, F(1, 2**32))

    def test_close_roots_and_bounded_failure(self):
        distance = F(1, 2**60)
        pair = isolate_roots((1 + distance, -(2 + distance), 1), 0, 2, bits=24)
        self.assertEqual(len(pair), 2)
        self.assertEqual(pair[0].upper, 1)
        self.assertGreater(pair[1].lower, 1)
        self.assertLessEqual(pair[1].lower, 1 + distance)
        self.assertGreaterEqual(pair[1].upper, 1 + distance)
        with self.assertRaisesRegex(ValueError, "exact subdivision budget"):
            isolate_roots((-2, 0, 1), 0, 2, node_limit=1)

    def test_nonroots_and_invalid_inputs(self):
        self.assertEqual(isolate_roots((2, 0, 1), -10, 10), ())
        with self.assertRaisesRegex(ValueError, "infinitely many roots"):
            isolate_roots((0, 0), 0, 1)
        with self.assertRaisesRegex(ValueError, "exact rational"):
            isolate_roots((1.5, 1), 0, 1)
