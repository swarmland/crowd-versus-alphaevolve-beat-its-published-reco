from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from algebraic_604 import construct
from verify_polar import CERTIFICATE, FRAME, inequalities, verify


class PolarCertificateTests(TestCase):
    def test_frame_and_rational_relaxation(self):
        self.assertTrue(all(sum(a*a for a in row) == 9 for row in FRAME))
        self.assertTrue(all(sum(a*b for a, b in zip(u, v, strict=True)) == 0
                            for u, v in combinations(FRAME, 2)))
        self.assertLess(2 * 70**2, 99**2)

    def test_relaxation_rows_match_incumbent_directions(self):
        rows = set()
        for vector in construct():
            positive = [abs(a) // 3 for a, _ in vector[:8]]
            real_last = tuple(a for a, _ in vector[8:])
            radical_last = tuple(b for _, b in vector[8:])
            if positive.count(2) == 1:
                self.assertEqual(sum(positive), 2)
                self.assertFalse(any(real_last + radical_last))
                continue
            if any(real_last):
                self.assertFalse(any(radical_last))
                rotated = [sum(a * b for a, b in zip(frame, real_last, strict=True))
                           for frame in FRAME]
                rows.add((tuple(297 * a for a in positive)
                          + tuple(Fraction(70, 3) * a for a in rotated), 1782))
            else:
                rotated = [sum(a * b for a, b in zip(frame, radical_last, strict=True))
                           for frame in FRAME]
                rows.add((tuple(positive) + tuple(Fraction(a, 9) for a in rotated), 6))
        self.assertEqual(rows, set(inequalities()))

    def test_reject_missing_box_and_negative_multiplier(self):
        leaves = json.loads(CERTIFICATE.read_text())
        with TemporaryDirectory() as directory:
            file = Path(directory) / "polar.json"
            file.write_text(json.dumps(leaves[1:]))
            with self.assertRaisesRegex(ValueError, "cover both halves"):
                verify(file)
            leaves[0][1][0][1] = -1
            file.write_text(json.dumps(leaves))
            with self.assertRaisesRegex(ValueError, "nonnegative multiplier"):
                verify(file)
