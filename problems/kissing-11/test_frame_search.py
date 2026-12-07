from fractions import Fraction
from unittest import TestCase

from algebraic_604 import product_in_ring
from frame_search import (improving_subset, primitive_ray, rotate_backbone_frame,
                          rotation, verify)


class RelativeFrameTests(TestCase):
    def test_nontrivial_orientation_is_exact(self):
        q = (128, 1, -1, 2)
        matrix = rotation(q)
        for i, row in enumerate(matrix):
            for j, other in enumerate(matrix):
                self.assertEqual(sum(x*y for x, y in zip(row, other, strict=True)), int(i == j))
        directions, maximum = rotate_backbone_frame(q)
        self.assertEqual(maximum, Fraction(3404, 1639))
        self.assertEqual(verify(directions), 604)
        with self.assertRaisesRegex(ValueError, "cross-contact cap"):
            rotate_backbone_frame((12, 0, 1, 0))

    def test_positive_field_scaling_keeps_the_same_ray(self):
        ray = ((1, 0), (0, -1)) + ((0, 0),) * 9
        scaled = tuple((2*b, a) for a, b in ray)
        self.assertEqual(primitive_ray(ray), primitive_ray(scaled))
        self.assertNotEqual(primitive_ray(ray), primitive_ray(tuple((-a,-b) for a,b in ray)))

    def test_replacements_must_be_jointly_compatible(self):
        x = ((1, 0), (0, 0)) + ((0, 0),) * 9
        y = ((0, 0), (1, 0)) + ((0, 0),) * 9
        left = x, product_in_ring(x,x), 1
        right = y, product_in_ring(y,y), 1
        self.assertEqual(improving_subset([left,right], limit=1), ((x,y),1))
        self.assertIsNone(improving_subset([left,left], limit=1))
        self.assertIsNone(improving_subset([left,right], limit=0))
