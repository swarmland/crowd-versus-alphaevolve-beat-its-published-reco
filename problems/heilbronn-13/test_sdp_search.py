from pathlib import Path
import unittest
from unittest.mock import patch

import sdp_search
from verify import normalized_area, read_points


class HeilbronnSdpSearchTests(unittest.TestCase):
    def test_moments_and_grid_scores_replay_the_exact_delta(self):
        path = Path(__file__).resolve().parents[2] / "runs/milp/heilbronn-13-best.txt"
        parent = read_points(path)
        with patch.object(sdp_search, "contact_signs", wraps=sdp_search.contact_signs) as moments:
            with patch.object(sdp_search, "polish", wraps=sdp_search.polish) as polish:
                result = sdp_search.search(parent, seed=1, budget=16)
        self.assertEqual(moments.call_count, 16)
        self.assertGreater(polish.call_count, 0)
        self.assertGreater(normalized_area(result), normalized_area(parent))
        self.assertEqual(sdp_search.search(parent, seed=1, budget=16), result)
        self.assertIs(sdp_search.search(parent, seed=1, budget=0), parent)

    def test_collinear_witness_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "collinear"):
            sdp_search.search([(i, 0) for i in range(13)], seed=1, budget=16)


if __name__ == "__main__":
    unittest.main()
