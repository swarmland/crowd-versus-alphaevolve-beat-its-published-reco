from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from lns_search import search
from verify import check, read_circles
import contact_packing_search

ROOT = Path(__file__).resolve().parents[2]


class SquareNeighborhoodTests(TestCase):
    def test_cluster_proposals_exercise_exact_tangencies(self):
        parent = read_circles(ROOT / "runs/multires/square-26-best.txt")
        sizes = []

        def select(*args):
            result = cluster_indices(*args)
            sizes.append(len(result))
            return result

        cluster_indices = contact_packing_search.cluster_indices
        with patch.object(contact_packing_search, "cluster_indices", side_effect=select):
            with patch.object(contact_packing_search, "three_disks",
                              wraps=contact_packing_search.three_disks) as tangency:
                result = search(parent, 1, 8)
        self.assertEqual(len(sizes), result.proposals)
        self.assertTrue(all(size >= 2 for size in sizes))
        self.assertGreater(tangency.call_count, 0)
        self.assertEqual(result.score, check(result.witness))
        self.assertGreaterEqual(result.score, check(parent))
