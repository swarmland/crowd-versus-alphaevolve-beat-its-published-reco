from fractions import Fraction
from pathlib import Path
from unittest import TestCase

from compact_external_seed import coarsen
from verify_external_signed import binary64, power_two
from verify_fine_certificate import PAPER_UPPER_BOUND, check

FOLDER = Path(__file__).resolve().parent


class CompactSeedTests(TestCase):
    def test_exact_binary64_ties_and_subnormal_values(self):
        unit = power_two(-53)
        self.assertEqual(binary64(1 + unit), 1)
        self.assertEqual(binary64(-1 - 3 * unit), -1 - 4 * unit)
        self.assertEqual(binary64(power_two(-1075)), 0)
        self.assertEqual(binary64(3 * power_two(-1075)), power_two(-1073))

    def test_exact_coarsening_scales_each_cell_average_and_preserves_total(self):
        heights = [-2, 5, 7, 0, 1, -9]
        self.assertEqual(coarsen(heights, 3), [3, 7, -8])
        self.assertEqual(sum(coarsen(heights, 3)), sum(heights))
        with self.assertRaisesRegex(ValueError, "must divide"):
            coarsen(heights, 4)

    def test_direct_and_packed_small_grid_and_the_strongest_historical_margin(self):
        small = FOLDER / "weill-seeded-400.txt"
        self.assertEqual(check(small, 400), check(small, 400, packed=True))
        path = FOLDER / "weill-seeded-6400.txt"
        bound, knot, digest = check(path, 6400, packed=True)
        self.assertEqual(knot, 1890)
        self.assertEqual(digest, "356062e794611c0c16079a1e12befd77a1f7c24cefce64d40aefee56528e8af4")
        self.assertEqual(PAPER_UPPER_BOUND - bound, Fraction(
            "439610756920455458838641843798403918038/25600000000000027768000000000007529900625"))
