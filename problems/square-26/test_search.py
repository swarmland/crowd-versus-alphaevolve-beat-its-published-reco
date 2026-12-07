import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from check_candidate import BASELINE_SCORE, check_candidate
from search import grow
from verify import check, read_circles

FOLDER = Path(__file__).resolve().parent


class RadiusSearchTests(unittest.TestCase):
    def setUp(self):
        self.baseline = read_circles(FOLDER / "circles.txt")

    def test_search_reproduces_bundled_gain(self):
        self.assertEqual(grow(self.baseline, 0), self.baseline)
        found = grow(self.baseline, 18)
        self.assertEqual(found, read_circles(FOLDER / "grown-circles.txt"))
        self.assertEqual(
            check_candidate(FOLDER / "grown-circles.txt"),
            Fraction(1317931470551293503, 500000000000000000),
        )

    def test_gate_rejects_tie_inferior_packing_and_overlap(self):
        with self.assertRaisesRegex(ValueError, "does not improve"):
            check_candidate(FOLDER / "circles.txt")
        with tempfile.TemporaryDirectory() as directory:
            candidate = Path(directory) / "circles.txt"
            shrunk = self.baseline.copy()
            x, y, radius = shrunk[0]
            shrunk[0] = x, y, radius - Fraction(1, 10**6)
            self.assertGreaterEqual(check(shrunk), Fraction(2635, 1000))
            self.assertLess(check(shrunk), BASELINE_SCORE)
            candidate.write_text("".join(f"{x} {y} {r}\n" for x, y, r in shrunk))
            with self.assertRaisesRegex(ValueError, "does not improve"):
                check_candidate(candidate)
            candidate.write_text("".join(f"{x} {y} {r}\n" for x, y, r in [shrunk[1]] + shrunk[1:]))
            with self.assertRaisesRegex(ValueError, "overlapping"):
                check_candidate(candidate)
