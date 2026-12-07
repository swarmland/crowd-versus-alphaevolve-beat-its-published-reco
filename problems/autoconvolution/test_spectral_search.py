from fractions import Fraction
from pathlib import Path
from unittest import TestCase

from finer_grid import lift, load, packed_score
from verify_fine_certificate import PAPER_UPPER_BOUND, check

FOLDER = Path(__file__).resolve().parent


class SpectralCertificatesTests(TestCase):
    def test_the_lift_preserves_the_exact_refined_parent(self):
        original = packed_score(load(FOLDER / "weill-seeded-6400.txt"))
        parent = load(FOLDER / "spectral-heights-6400.txt")
        expected = Fraction(
            "59453117088313674003681116800151334400/40960000000000116774400000000083229129"
        )
        self.assertEqual(packed_score(parent), expected)
        self.assertLess(expected, original)
        self.assertEqual(packed_score(lift(parent, 2)), expected)

    def test_large_certificate_matches_the_historical_rational_margin(self):
        score, knot, digest = check(
            FOLDER / "spectral-heights-12800.txt", 12800, packed=True
        )
        self.assertEqual(knot, 3780)
        self.assertEqual(
            digest, "5d7adbc9c95a6d38866063dcacdfb6ebf682b3bc3312dd356b215315d98cb049"
        )
        self.assertEqual(
            PAPER_UPPER_BOUND - score,
            Fraction(
                "17779112760882581269618115299696583062/1023999999999993035200000000011842880625"
            ),
        )
