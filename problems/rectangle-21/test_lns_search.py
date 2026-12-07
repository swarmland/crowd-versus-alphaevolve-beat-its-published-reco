from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import lns_search
import contact_packing_search
from verify import check, read_circles

ROOT = Path(__file__).resolve().parents[2]


class RectangleNeighborhoodTests(TestCase):
    def test_cluster_proposals_exercise_aspect_and_wall_contacts(self):
        parent = read_circles(ROOT / "runs/multires/rectangle-21-best.txt")
        spans = set()
        original = lns_search.candidate_frames

        def frames(disks, fixed, step):
            for left, right, bottom, top in original(disks, fixed, step):
                self.assertEqual(right-left+top-bottom, 2)
                self.assertTrue(all(left <= x-r and x+r <= right and
                                    bottom <= y-r and y+r <= top for x, y, r in fixed))
                spans.add(right-left)
                yield left, right, bottom, top

        with patch.object(lns_search, "candidate_frames", side_effect=frames):
            with patch.object(contact_packing_search, "tangencies",
                              wraps=contact_packing_search.tangencies) as contacts:
                result = lns_search.search(parent, 1, 8)
        self.assertGreater(len(spans), 1)
        self.assertGreater(contacts.call_count, 0)
        self.assertEqual(result.score, check(result.witness))
        self.assertGreaterEqual(result.score, check(parent))
