from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import map_search
import multires_search
from verify import normalized_area, read_points

ROOT = Path(__file__).resolve().parents[2]


class HeilbronnContinuationTests(TestCase):
    def test_exact_roots_and_coarse_to_fine_allocations(self):
        parent = read_points(ROOT / "runs/sdp/heilbronn-13-best.txt")
        self.assertEqual(multires_search.search(parent, seed=1, budget=0), parent)
        reports = []

        def levels(*args, **kwargs):
            result = run_levels(*args, **kwargs)
            reports.extend(result.levels)
            return result

        run_levels = multires_search.run_levels
        with patch.object(multires_search, "run_levels", side_effect=levels):
            with patch.object(map_search, "enclose_root", wraps=map_search.enclose_root) as root:
                candidate = multires_search.search(parent, seed=1, budget=24)
        self.assertGreater(root.call_count, 0)
        self.assertEqual(sum(level.proposals for level in reports), 24)
        self.assertTrue(all(level.proposals for level in reports))
        self.assertGreater(normalized_area(candidate), normalized_area(parent))

    def test_rejects_invalid_parent_before_normalization(self):
        with self.assertRaisesRegex(ValueError, "13 distinct"):
            multires_search.search([], seed=1, budget=0)
