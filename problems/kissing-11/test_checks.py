import tempfile
import unittest
from pathlib import Path

from audit import check_angles
from verify import distance_bounds, read_points


class CertificateTests(unittest.TestCase):
    def test_exact_boundary(self):
        # Two equal-length vectors at 60 degrees.
        points = [(1, 1, 0), (1, 0, 1)]
        self.assertEqual(distance_bounds(points), (2, 2))
        self.assertEqual(check_angles(points), 1)

    def test_duplicate_and_antipodal(self):
        with self.assertRaises(ValueError):
            distance_bounds([(1, 0), (1, 0)])
        with self.assertRaises(ValueError):
            check_angles([(1, 0), (1, 0)])
        self.assertEqual(check_angles([(1, 0), (-1, 0)]), 1)

    def test_malformed_certificate(self):
        rows = Path(__file__).with_name("centers.txt").read_text().splitlines()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "points.txt"
            for changed in (rows[1:], ["1"] + rows[1:], ["0 " * 11] + rows[1:],
                            ["0.5 " * 11] + rows[1:]):
                path.write_text("\n".join(changed))
                with self.assertRaises(ValueError):
                    read_points(path)
