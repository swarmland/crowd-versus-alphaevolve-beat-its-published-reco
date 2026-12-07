from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import unittest

from check_candidate import validate_angles
from polish import polish_direction, search, unit
from seeded_search import certify_trial, dot


class AngularPolishTests(unittest.TestCase):
    def test_rational_kkt_step_improves_a_high_precision_direction(self):
        with localcontext() as ctx:
            ctx.prec = 70
            points = [(D(1), D(0)), (D(-1), D(0))]
            initial = unit((D("0.7"), D("0.7")))
            changed, step = polish_direction(initial, points, F(3, 10))
            self.assertIsInstance(step, F)
            self.assertGreater(step, 0)
            self.assertLess(max(dot(changed, point) for point in points),
                            max(dot(initial, point) for point in points))

    def test_polish_extends_small_fixture_and_rejects_rounding_violation(self):
        start = [(1, 0), (-1, 0)]
        result = search(start, seed=1, budget=16, hop=True)
        self.assertGreater(len(result), len(start))
        self.assertEqual(search(start, seed=1, budget=16, hop=True), result)
        validate_angles(result)
        self.assertIsNone(certify_trial((D("0.49"), D("0.872")), [((1, 0), 1)], 4))
