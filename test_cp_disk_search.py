from fractions import Fraction as F
from unittest import TestCase

from cp_disk_search import separated, topology


class DiskTopologyTests(TestCase):
    def test_contacts_respect_the_frame_and_exclude_overlaps(self):
        frame = (F(0), F(1), F(0), F(1))
        initial = ((F(1, 4), F(1, 2), F(1, 8)), (F(3, 4), F(1, 2), F(1, 8)))
        result = topology(initial, (1, 0), [], frame, F(1, 64), 1)
        self.assertIsNotNone(result)
        self.assertGreater(sum(disk[2] for disk in result), F(1, 4))
        self.assertTrue(separated(*result))
        for x, y, radius in result:
            self.assertTrue(0 < radius <= min(x, y, 1 - x, 1 - y))
