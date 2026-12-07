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
        self.assertEqual(grow(self.baseline, 18), read_circles(FOLDER / "grown-circles.txt"))
        self.assertEqual(
            check_candidate(FOLDER / "grown-circles.txt"),
            Fraction(2365832271650096461, 1000000000000000000),
        )

    def test_gate_rejects_tie_inferior_packing_perimeter_and_overlap(self):
        with self.assertRaisesRegex(ValueError, "does not improve"):
            check_candidate(FOLDER / "circles.txt")
        shrunk = self.baseline.copy()
        x, y, radius = shrunk[0]
        shrunk[0] = x, y, radius - Fraction(1, 10**6)
        self.assertGreaterEqual(check(shrunk), Fraction(2365, 1000))
        self.assertLess(check(shrunk), BASELINE_SCORE)

        with tempfile.TemporaryDirectory() as directory:
            candidate = Path(directory) / "circles.txt"
            for circles, diagnostic in (
                (shrunk, "does not improve"),
                ([(x + 10, y, radius)] + self.baseline[1:], "perimeter four"),
                ([self.baseline[1]] + self.baseline[1:], "overlapping"),
            ):
                candidate.write_text("".join(f"{x} {y} {r}\n" for x, y, r in circles))
                with self.assertRaisesRegex(ValueError, diagnostic):
                    check_candidate(candidate)
