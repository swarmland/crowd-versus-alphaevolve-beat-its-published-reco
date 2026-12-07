from fractions import Fraction as F
from unittest import TestCase

from disk_contacts import tangencies, three_disks


class DiskContactTests(TestCase):
    def test_three_squared_distances_give_an_exact_rational_root(self):
        anchors = ((0, 0, 0), (2, 0, 0), (1, 2, 0))
        result = three_disks(anchors)
        self.assertEqual(result, (((F(1), F(3, 4)), (F(5, 4), F(5, 4))),))
        ((x, y), (radius, _)), = result
        for u, v, s in anchors:
            self.assertEqual((x-u)**2+(y-v)**2, (radius+s)**2)

    def test_wall_contacts_retain_rational_center_and_root_bounds(self):
        result = tangencies((0, 0, 0), (1, 0, 0, 1), (0, 1, 0, 1))
        ((x, y), (lower, upper)), = result
        self.assertTrue(all(isinstance(value, F) for value in (x, y, lower, upper)))
        self.assertEqual((x, y), (1, 1))
        self.assertLessEqual(lower**2, 2)
        self.assertGreaterEqual(upper**2, 2)
        self.assertEqual(tangencies((0, 0, 0), (1, 0, 0, 1), (2, 0, 0, 2)), ())

    def test_sturm_isolates_disk_and_wall_contact_roots(self):
        anchors = ((0, 0, 0), (2, 0, 0), (1, 2, 0))
        self.assertEqual(three_disks(anchors, isolate=True), three_disks(anchors))
        ((x, y), (lower, upper)), = tangencies(
            (0, 0, 0), (1, 0, 0, 1), (0, 1, 0, 1), isolate=True
        )
        self.assertEqual((x, y), (1, 1))
        self.assertLess(lower * lower, 2)
        self.assertGreater(upper * upper, 2)
        self.assertLessEqual(upper - lower, F(1, 2**140))
