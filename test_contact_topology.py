from fractions import Fraction
from importlib.util import find_spec
from itertools import combinations
from unittest import TestCase, skipUnless

from contact_topology import select_topology, valid_selection


class ExactTopologyValidationTests(TestCase):
    def test_reject_conflicts_groups_and_duplicate_ids(self):
        self.assertTrue(valid_selection(4, (0, 2), ((1, 2),), (((0, 1), 1, 1),)))
        self.assertFalse(valid_selection(4, (1, 2), ((1, 2),), ()))
        self.assertFalse(valid_selection(4, (0, 0), (), ()))
        self.assertFalse(valid_selection(4, (0, 1), (), (((0, 1), 1, 1),)))


@skipUnless(find_spec("ortools") is not None, "optional OR-Tools proposal dependency")
class ContactTopologyTests(TestCase):
    def test_matches_exhaustive_exact_integer_optimum(self):
        weights = (8, 2, 3, 4, 2, 1)
        conflicts = ((0, 2), (0, 3), (1, 2), (3, 4))
        options = ((0, 1, 2), (3, 4, 5))
        groups = tuple((group, 1, 2) for group in options)
        best = max(
            sum(weights[i] for i in choice)
            for length in range(len(weights) + 1)
            for choice in combinations(range(len(weights)), length)
            if not any(a in choice and b in choice for a, b in conflicts)
            and all(1 <= len(set(choice).intersection(group)) <= 2 for group in options)
        )
        actual = select_topology(
            weights, conflicts=conflicts, groups=groups, incumbent=(1, 4)
        )
        self.assertEqual(actual.weight, best)
        self.assertEqual(actual.status, "OPTIMAL")

    def test_honest_fallback_and_integer_model_validation(self):
        selected = select_topology((4, 1), incumbent=(1,), budget=Fraction(1, 10**30))
        self.assertEqual((selected.selected, selected.weight), ((1,), 1))
        self.assertEqual(selected.status, "UNKNOWN")
        with self.assertRaisesRegex(ValueError, "integer weights"):
            select_topology((1.5, 1))
        with self.assertRaisesRegex(ValueError, "incumbent violates"):
            select_topology((1, 2), conflicts=((0, 1),), incumbent=(0, 1))
        with self.assertRaisesRegex(ValueError, "cardinality"):
            select_topology((1, 2), groups=(((0, 1), 0.0, 1),))
