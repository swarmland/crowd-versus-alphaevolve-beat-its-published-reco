from fractions import Fraction
from importlib.util import find_spec
from pathlib import Path
from unittest import TestCase, skipUnless
from unittest.mock import patch

import lns_search
from verify import integer_heights, score

ROOT = Path(__file__).resolve().parents[2]


class SignedPeakRepairTests(TestCase):
    def test_peak_polynomial_matches_the_direct_signed_convolution(self):
        heights, first, second = (9, -3, 4, 2), (1, -2, 1, 0), (0, 1, -2, 1)
        u, v = Fraction(1, 3), Fraction(-2, 5)
        trial = tuple(
            h + u * x + v * y for h, x, y in zip(heights, first, second, strict=True)
        )
        for index in range(7):
            polynomial = lns_search.peak_polynomial(heights, first, second, index, -1)
            direct = sum(
                a * b
                for i, a in enumerate(trial)
                for j, b in enumerate(trial)
                if i + j == index
            )
            self.assertEqual(
                sum(c * u**a * v**b for (a, b), c in polynomial.items()), -direct
            )
        self.assertEqual(
            sum(lns_search.apply(heights, first, second, u, v)), sum(heights)
        )
        with self.assertRaisesRegex(ValueError, "positive signed mass"):
            lns_search.search((2, -2), 1, 8)

    @skipUnless(find_spec("sympy") is not None, "optional SymPy proposal dependency")
    def test_fixed_search_exercises_bounded_roots_and_certifies_the_gain(self):
        raw = (ROOT / "runs/multires/autoconvolution-best.txt").read_text()
        parent = integer_heights([Fraction(line) for line in raw.splitlines()])
        roots = []
        examine = lns_search.inspect_contacts

        def tracked(*args, **kwargs):
            result = examine(*args, **kwargs)
            roots.append(len(result.roots))
            return result

        with patch.object(lns_search, "inspect_contacts", side_effect=tracked):
            outcome = lns_search.search(parent, 1, 48)
        self.assertIsNotNone(outcome)
        self.assertGreater(sum(roots), 0)
        self.assertLess(outcome.score, score(parent))
        self.assertEqual(outcome.score, score(outcome.witness))
