from fractions import Fraction
from pathlib import Path
import unittest

from compare import PUBLISHED_SCORE
from finer_grid import PAPER_BOUND, certify, compare, lift, load


class FinerGridTests(unittest.TestCase):
    def test_grid_embedding_preserves_signed_objective(self):
        for original in ([1, -2, 4], [-5, 3, -2, 8], [2]):
            baseline = certify(original)
            for factor in (2, 3, 4):
                with self.subTest(original=original, factor=factor):
                    self.assertEqual(certify(lift(original, factor)), baseline)

    def test_rejects_wrong_grid_and_zero_integral(self):
        with self.assertRaisesRegex(ValueError, "refine"):
            compare([1, 1], [1, 2, 3])
        with self.assertRaisesRegex(ValueError, "zero integral"):
            compare([1], [1, -1])

    def test_frozen_witnesses_improve_each_refined_grid(self):
        folder = Path(__file__).resolve().parent
        root = folder.parents[1]
        source = certify(load(folder / "heights.txt"))
        self.assertEqual(source, PUBLISHED_SCORE)
        parent = load(root / "runs/milp/autoconvolution-best.txt")
        for bins in (300, 600, 1200):
            candidate = load(folder / f"fine-heights-{bins}.txt")
            self.assertEqual(len(candidate), bins)
            old, new = compare(parent, candidate)
            self.assertGreater(old, new)
            self.assertLess(new, source)
            parent = candidate
        self.assertEqual(new, Fraction(
            "131237751150858926327003944389054300/90000000000000118200000000000038809"))
        self.assertEqual(PAPER_BOUND - new, Fraction(
            "596405530713279553222534756876689162/56250000000000073875000000000024255625"))


    def test_2400_bin_continuation_certifies_the_historical_margin(self):
        folder = Path(__file__).resolve().parent
        parent = load(folder / "fine-heights-1200.txt")
        candidate = load(folder / "fine-heights-2400.txt")
        self.assertEqual(len(candidate), 2400)
        old, new = compare(parent, candidate)
        self.assertGreater(old, new)
        self.assertEqual(new, Fraction(
            "233261334368330338404937103953124000/160000000000000045600000000000003249"))
        self.assertEqual(PAPER_BOUND - new, Fraction(
            "1091666019793580357714310029300482582/100000000000000028500000000000002030625"))


if __name__ == "__main__":
    unittest.main()
