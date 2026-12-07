from fractions import Fraction
from importlib.util import find_spec
from pathlib import Path
from unittest import TestCase, skipUnless
from unittest.mock import patch

import lns_search
from verify import determinant, normalized_area, read_points

ROOT = Path(__file__).resolve().parents[2]


class AreaRepairTests(TestCase):
    def test_two_parameter_polynomial_matches_an_independent_determinant(self):
        points = ((0, 0), (2, 0), (0, 1))
        first = ((1, 0), (0, 0), (0, 1))
        second = ((0, 0), (0, 1), (1, 0))
        u, v = Fraction(1, 3), Fraction(-2, 5)
        terms = lns_search.area_polynomial(points, first, second, (0, 1, 2), 1)
        self.assertEqual(
            sum(c * u**a * v**b for (a, b), c in terms.items()),
            determinant(*lns_search.shifted(points, first, second, u, v)),
        )

    @skipUnless(find_spec("sympy") is not None, "optional SymPy proposal dependency")
    def test_repair_exercises_bounded_active_intersections(self):
        parent = read_points(ROOT / "runs/multires/heilbronn-13-best.txt")
        root_counts = []
        examine = lns_search.inspect_contacts

        def tracked(*args, **kwargs):
            result = examine(*args, **kwargs)
            root_counts.append(len(result.roots))
            return result

        with patch.object(lns_search, "inspect_contacts", side_effect=tracked):
            result = lns_search.search(parent, 1, 32)
        self.assertGreater(sum(root_counts), 0)
        self.assertGreaterEqual(normalized_area(result), normalized_area(parent))
