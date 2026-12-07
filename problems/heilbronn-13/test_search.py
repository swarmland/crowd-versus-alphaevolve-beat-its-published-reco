import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from check_candidate import check_candidate
from search import improve
from verify import read_points

FOLDER = Path(__file__).resolve().parent


class CoordinateSearchTests(unittest.TestCase):
    def test_search_reproduces_bundled_gain(self):
        baseline = read_points(FOLDER / "points.txt")
        candidate = FOLDER / "improved-points.txt"
        self.assertEqual(improve(baseline, 0), baseline)
        self.assertEqual(improve(baseline, 18), read_points(candidate))
        self.assertEqual(
            check_candidate(candidate),
            Fraction(630527571738211577814941165842435, 20381091679155835765820455182920848),
        )

    def test_gate_rejects_ties_and_degenerate_configurations(self):
        baseline = FOLDER / "points.txt"
        with self.assertRaisesRegex(ValueError, "does not improve"):
            check_candidate(baseline)
        points = read_points(baseline)
        with tempfile.TemporaryDirectory() as directory:
            candidate = Path(directory) / "points.txt"
            for rows, diagnostic in (
                ([(3*y+2, x-y) for x, y in points], "does not improve"),
                ([(x, 2*x) for x in range(13)], "collinear"),
                ([points[1]] + points[1:], "distinct planar points"),
            ):
                candidate.write_text("".join(f"{x} {y}\n" for x, y in rows))
                with self.assertRaisesRegex(ValueError, diagnostic):
                    check_candidate(candidate)
