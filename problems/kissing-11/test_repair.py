from pathlib import Path
import unittest

from check_candidate import read_vectors, validate_angles
from repair import remove_neighborhood, restore_removed, search


class AngularRepairTests(unittest.TestCase):
    def test_remove_and_repair_a_complete_fixture(self):
        parent = [(1, 0), (-1, 0)]
        kept, removed = remove_neighborhood(parent, (1.0, 0.0), 1)
        self.assertEqual(kept, [(-1, 0)])
        self.assertEqual(removed, [(1, 0)])
        self.assertEqual(restore_removed(kept, removed), [(-1, 0), (1, 0)])
        self.assertEqual(restore_removed(kept, [(-1, 0)]), kept)
        repaired = search(parent, seed=4, budget=32)
        self.assertGreaterEqual(len(repaired), len(parent))
        validate_angles(repaired)

    def test_exact_count_is_never_lost_and_run_is_repeatable(self):
        root = Path(__file__).resolve().parents[2]
        initial = read_vectors(root / "runs/evolution/kissing-11-best.txt")
        candidate = search(initial, seed=1, budget=64)
        self.assertGreaterEqual(len(candidate), len(initial))
        self.assertEqual(search(initial, seed=1, budget=64), candidate)
        self.assertEqual(search(initial, seed=1, budget=0), initial)
        validate_angles(candidate)
