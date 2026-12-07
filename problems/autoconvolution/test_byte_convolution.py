from fractions import Fraction
from pathlib import Path
from random import Random
from unittest import TestCase

from compare import radix_score
from finer_grid import packed_score
from verify import convolve
from verify_fine_certificate import byte_coefficients, check, PAPER_UPPER_BOUND

FOLDER = Path(__file__).resolve().parent


class ByteConvolutionTests(TestCase):
    def test_each_signed_coefficient_matches_direct_multiplication(self):
        edge_cases = [
            [-1], [0], [4, -4, 0, 0], [1, -7, 1], [100, -10000, 1000],
            [0, -17, 0, -16, 0, 393, 0, 0],
        ]
        rng = Random(918)
        fixtures = edge_cases + [
            [rng.randint(-2**100, 2**100) for _ in range(length)]
            for length in range(1, 201)
        ]
        for heights in fixtures:
            with self.subTest(length=len(heights)):
                self.assertEqual(list(byte_coefficients(heights)), convolve(heights))
                if sum(heights):
                    self.assertEqual(packed_score(heights), radix_score(heights))

    def test_the_packed_checker_reproduces_the_historical_margin(self):
        source = check(FOLDER / "fine-heights-19200.txt", 19200, packed=True)
        score, peak, digest = source
        self.assertEqual(peak, 29383)
        self.assertEqual(digest, "218fbeadf1b1941075d20e3872a7b48a8eb641b955fb790cfc97167e2897c51b")
        self.assertEqual(PAPER_UPPER_BOUND - score, Fraction(
            "455249882583461026996781331058209942/40960000000000020160000000000002480625"))

    def test_previous_large_grid_certificates_are_unchanged(self):
        known = {
            4800: Fraction(
                "8396681801413492587968882601336268800/5759999999999998939200000000000048841"),
            9600: Fraction(
                "134346029884442956555889671243641676800/92160000000000160492800000000069872881"),
        }
        for bins, expected in known.items():
            with self.subTest(bins=bins):
                bound, _, _ = check(FOLDER / f"fine-heights-{bins}.txt", bins, packed=True)
                self.assertEqual(bound, expected)
