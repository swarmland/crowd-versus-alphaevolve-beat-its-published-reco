from fractions import Fraction as F
from importlib.util import find_spec
from unittest import TestCase, skipUnless

from contact_elimination import coordinate_ranges, inspect_contacts


class RationalShapeTests(TestCase):
    def test_interval_back_substitution_checks_the_denominator(self):
        self.assertEqual(coordinate_ranges([((F(1),), (F(2), F(1)))], (F(0), F(2))),
                         ((F(1, 4), F(1, 2)), (F(0), F(2))))
        self.assertIsNone(coordinate_ranges([((F(1),), (F(0), F(1)))], (F(-1), F(1))))


@skipUnless(find_spec("sympy") is not None, "optional SymPy proposal dependency")
class ContactEliminationTests(TestCase):
    def test_disk_tangency_has_an_exact_rational_center(self):
        equations = [
            {(2, 0, 0): 1, (0, 2, 0): 1, (0, 0, 2): -1, (1, 0, 0): -2*x,
             (0, 1, 0): -2*y, (0, 0, 0): x*x+y*y}
            for x, y in ((0, 0), (2, 0), (1, 2))
        ]
        result = inspect_contacts(equations, 3, 0, 3)
        self.assertEqual(result.status, "isolated")
        self.assertEqual(result.eliminant, (F(-25, 16), F(0), F(1)))
        candidate = result.roots[0]
        self.assertEqual(candidate.coordinates, ((F(1), F(1)),
                                                (F(3, 4), F(3, 4)), (F(5, 4), F(5, 4))))
        x, y, r = (interval[0] for interval in candidate.coordinates)
        for u, v in ((0, 0), (2, 0), (1, 2)):
            self.assertEqual((x-u)**2+(y-v)**2, r*r)

    def test_irrational_root_and_repeated_root(self):
        line = {(1, 0): 1, (0, 1): -1}
        irrational = inspect_contacts((line, {(0, 2): 1, (0, 0): -2}), 2, 0, 3)
        left, right = irrational.roots[0].coordinates[0]
        self.assertLess(left**2, 2)
        self.assertGreater(right**2, 2)
        self.assertLess(right-left, F(1, 2**63))
        repeated = inspect_contacts((line, {(0, 2): 1, (0, 1): -2, (0, 0): 1}), 2, 0, 3)
        self.assertEqual(repeated.roots[0].multiplicity, 2)
        self.assertEqual(repeated.roots[0].coordinates, ((F(1), F(1)), (F(1), F(1))))

    def test_nonisolating_and_invalid_systems(self):
        self.assertEqual(inspect_contacts(({(1, 0): 1},), 2, 0, 1).status,
                         "positive-dimensional")
        self.assertEqual(inspect_contacts(({(0, 0): 1},), 2, 0, 1).status, "inconsistent")
        with self.assertRaisesRegex(ValueError, "at most quadratic"):
            inspect_contacts(({(3, 0): 1},), 2, 0, 1)
        with self.assertRaisesRegex(ValueError, "ordered bounds"):
            inspect_contacts(({(1, 0): 1},), 2, 0.5, 1)

    def test_sturm_projection_agrees_with_the_exact_sympy_path(self):
        line = {(1, 0): 1, (0, 1): -1}
        for polynomial, multiplicity in (
            ({(0, 2): 1, (0, 0): -2}, 1),
            ({(0, 2): 1, (0, 1): -2, (0, 0): 1}, 2),
        ):
            old = inspect_contacts((line, polynomial), 2, 0, 3)
            new = inspect_contacts((line, polynomial), 2, 0, 3, use_sturm=True)
            self.assertEqual(new.status, "isolated")
            self.assertEqual(new.eliminant, old.eliminant)
            (root,), (reference,) = new.roots, old.roots
            self.assertEqual(root.multiplicity, multiplicity)
            for (left, right), (low, high) in zip(
                root.coordinates, reference.coordinates, strict=True
            ):
                self.assertLessEqual(left, high)
                self.assertLessEqual(low, right)
