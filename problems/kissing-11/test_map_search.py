import unittest
from unittest.mock import patch

from check_candidate import compatible, squared_norm, validate_angles
import map_search
from map_search import polish_ray, search
from seeded_search import certify_trial


class KissingMapSearchTests(unittest.TestCase):
    def test_exact_angular_crossing_but_full_checker_rejects_other_contact(self):
        ray, contact = (2, 1), (1, 0)
        polished, bracket = polish_ray(ray, contact)
        self.assertGreater(bracket.newton_steps, 0)

        def residual(t):
            return 3 * (2 - 2*t)**2 - 1

        self.assertGreaterEqual(residual(bracket.lower), 0)
        self.assertLessEqual(residual(bracket.upper), 0)
        self.assertTrue(compatible(polished, squared_norm(polished), contact, 1))
        blockers = [(contact, 1), ((0, 1), 1)]
        self.assertIsNone(certify_trial(polished, blockers, scale=10**13))
        with self.assertRaisesRegex(ValueError, "angle below 60"):
            validate_angles([contact, (2, 1)])

    def test_map_search_runs_contacts_and_adds_checked_fixture_directions(self):
        parent = [(1, 0), (-1, 0)]
        with patch.object(map_search, "enclose_root", wraps=map_search.enclose_root) as roots:
            candidate = search(parent, seed=1, budget=48)
        self.assertGreater(roots.call_count, 0)
        self.assertGreater(len(candidate), len(parent))
        self.assertEqual(search(parent, seed=1, budget=48), candidate)
        self.assertIs(search(parent, seed=1, budget=0), parent)
        validate_angles(candidate)

    def test_nonpositive_dot_does_not_treat_antipodes_as_a_contact(self):
        self.assertEqual(polish_ray((-2, 1), (1, 0)), ((-2, 1), None))
        self.assertEqual(polish_ray((1, 2), (1, 0)), ((1, 2), None))
        self.assertEqual(polish_ray((2, 0), (1, 0)), ((2, 0), None))


if __name__ == "__main__":
    unittest.main()
