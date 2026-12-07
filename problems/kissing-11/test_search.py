import tempfile
import unittest
from pathlib import Path

from check_candidate import check_candidate, validate_angles
from search import extend


class SearchTests(unittest.TestCase):
    def test_orthogonal_extension_and_trial_limit(self):
        points = [(1, 0), (-1, 0)]
        self.assertEqual(extend(points, trials=0), points)
        found = extend(points, trials=4)
        self.assertEqual(found, [(1, 0), (-1, 0), (0, 1), (0, -1)])
        validate_angles(found)

    def test_gate_accepts_valid_extension_of_small_fixture(self):
        with tempfile.TemporaryDirectory() as folder:
            candidate = Path(folder) / "candidate.txt"
            candidate.write_text("1 0 0 0 0 0 0 0 0 0 0\n-1 0 0 0 0 0 0 0 0 0 0\n")
            self.assertEqual(check_candidate(candidate, baseline=1), 2)

    def test_gate_rejects_baseline_and_duplicate_direction(self):
        baseline = Path(__file__).with_name("centers.txt")
        with self.assertRaisesRegex(ValueError, "593 directions do not improve on 593"):
            check_candidate(baseline)
        with tempfile.TemporaryDirectory() as folder:
            candidate = Path(folder) / "candidate.txt"
            first = baseline.read_text().splitlines()[0]
            candidate.write_text(f"{first}\n{first}\n")
            with self.assertRaisesRegex(ValueError, "angle below 60 degrees"):
                check_candidate(candidate, baseline=1)
            candidate.write_text("1 2\n")
            with self.assertRaisesRegex(ValueError, "11 integer coordinates"):
                check_candidate(candidate, baseline=1)
