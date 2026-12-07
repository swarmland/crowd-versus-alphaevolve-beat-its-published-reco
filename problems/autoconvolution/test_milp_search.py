from fractions import Fraction as F
from pathlib import Path
import unittest
from unittest.mock import patch

from compare import radix_score
import contact_homotopy
import milp_search
from map_search import polish_step
from verify import integer_heights, score


class ConvolutionMilpSearchTests(unittest.TestCase):
    def test_peak_homotopy_corrects_the_affine_crossing(self):
        peaks = ((5, -4, 1), (1, 4, 0))
        contact = polish_step(peaks, crossing_point=contact_homotopy.continue_intersection)
        self.assertTrue(F(1, 2) < contact < F(3, 5))
        self.assertLess(abs(contact**2 - 8*contact + 4), F(1, 10**35))

    def test_seeded_gain_checks_four_models_and_preserves_mass(self):
        path = Path(__file__).resolve().parents[2] / "runs/map/autoconvolution-best.txt"
        parent = integer_heights([F(row) for row in path.read_text().splitlines()])
        with patch.object(milp_search, "select", wraps=milp_search.select) as models:
            with patch.object(contact_homotopy, "track_contact",
                              wraps=contact_homotopy.track_contact) as roots:
                candidate, exact = milp_search.search(parent, seed=1, budget=16)
        self.assertEqual(models.call_count, 16)
        self.assertTrue(all(len(call.args[0]) == 4 for call in models.call_args_list))
        self.assertGreater(roots.call_count, 0)
        self.assertEqual(exact, radix_score(candidate))
        self.assertLess(exact, score(parent))
        mass = abs(sum(parent))
        scale = max(1, (milp_search.GRID_MASS + mass - 1) // mass)
        self.assertEqual(sum(candidate), mass * scale)
        self.assertEqual(milp_search.search(parent, seed=1, budget=16), (candidate, exact))
        self.assertEqual(milp_search.search(parent, seed=1, budget=0), (parent, score(parent)))
        with self.assertRaisesRegex(ValueError, "zero integral"):
            milp_search.search([1, -1] * 75, seed=1, budget=8)


if __name__ == "__main__":
    unittest.main()
