from fractions import Fraction
import unittest
from unittest.mock import patch

from check_candidate import validate_angles
import sdp_search
from seeded_search import certify_trial


class KissingSdpSearchTests(unittest.TestCase):
    def test_rounding_and_polishing_extend_exact_fixture(self):
        parent = [(1, 0), (-1, 0)]
        with patch.object(sdp_search, "contact_signs",
                          wraps=sdp_search.contact_signs) as moments:
            with patch.object(sdp_search, "polish", wraps=sdp_search.polish) as polish:
                candidate = sdp_search.search(parent, seed=1, budget=48)
        self.assertGreater(moments.call_count, 0)
        self.assertGreater(polish.call_count, 0)
        self.assertGreater(len(candidate), len(parent))
        validate_angles(candidate)
        self.assertEqual(sdp_search.search(parent, seed=1, budget=48), candidate)
        self.assertIs(sdp_search.search(parent, seed=1, budget=0), parent)

    def test_conflicting_integer_trial_is_rejected(self):
        blocker = [((1, 0), 1)]
        self.assertIsNone(certify_trial((Fraction(2, 3), Fraction(1, 3)),
                                       blocker, scale=10**13))
        with self.assertRaisesRegex(ValueError, "angle below 60"):
            sdp_search.search([(1, 0), (2, 1)], seed=1, budget=1)


if __name__ == "__main__":
    unittest.main()
