from fractions import Fraction
import unittest
from unittest.mock import patch

from check_candidate import squared_norm, validate_angles
import milp_search
from milp_search import angular_polynomial, search, select_ray
from seeded_search import certify_trial


class KissingMilpSearchTests(unittest.TestCase):
    def test_multicontact_choice_and_homotopy_correction(self):
        ray = (2, 1)
        fixed = [((1, 0), 1), ((0, 1), 1)]
        with patch.object(milp_search, "select", wraps=milp_search.select) as choices:
            with patch.object(milp_search, "track_contact",
                              wraps=milp_search.track_contact) as roots:
                proposals = select_ray(ray, fixed)
        models = choices.call_args.args[0]
        self.assertEqual(len(models), 2)
        self.assertTrue(all(len(model.rows) == 2 for model in models))
        self.assertGreater(roots.call_count, 0)
        self.assertGreater(len(proposals), 1)
        self.assertEqual(angular_polynomial(ray, (-2, 0), (1, 0), 1), (-11, 24, -12))
        self.assertIsNone(certify_trial((Fraction(2, 3), Fraction(1, 3)), fixed, scale=10**13))

    def test_seeded_fixture_extends_and_replays(self):
        parent = [(1, 0), (-1, 0)]
        candidate = search(parent, seed=1, budget=48)
        self.assertGreater(len(candidate), len(parent))
        validate_angles(candidate)
        self.assertEqual(candidate, search(parent, seed=1, budget=48))
        self.assertIs(search(parent, seed=1, budget=0), parent)
        with self.assertRaisesRegex(ValueError, "angle below 60"):
            validate_angles(parent + [parent[0]])


if __name__ == "__main__":
    unittest.main()
