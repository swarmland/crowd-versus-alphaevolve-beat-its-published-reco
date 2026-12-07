from unittest import TestCase

from algebraic_604 import construct, product_in_ring
from multires_search import (REPLACEMENT_FILE, audit_pool, check_replacements,
                              compatible, integer_ray, read_pool, search, verify)


def vector(*coords):
    return tuple(coords) + ((0, 0),) * (11 - len(coords))


class GeneralAlgebraicSearchTests(TestCase):
    def test_unequal_norms_preserve_the_exact_60_degree_boundary(self):
        first = vector((2, 0), (2, 0), (0, 0))
        second = vector((1, 0), (0, 0), (1, 0))
        self.assertEqual(verify([first, second]), 2)
        close = vector((0, 1), (0, 1), (0, 0))
        self.assertFalse(compatible(first, close, product_in_ring(first, first),
                                    product_in_ring(close, close)))

    def test_zero_direction_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "strictly positive"):
            verify([vector()])

    def test_rounded_structural_rounds_replay(self):
        parent = tuple(integer_ray((sign,) + (0,) * 10) for sign in (-1, 1))
        rays = read_pool()
        expected = tuple(construct())
        resumed = search(parent, rays, seed=1, budget=16)
        self.assertEqual(verify(resumed), 604)
        self.assertEqual(resumed, expected)
        self.assertEqual(audit_pool(resumed, rays), 0)
        self.assertEqual(search(parent, rays, seed=1, budget=0), parent)

    def test_finite_replacement_injection_and_wrong_blocker_rejection(self):
        pool = read_pool()
        original = tuple(construct())
        assignment = tuple(map(int, REPLACEMENT_FILE.read_text().split()))
        self.assertEqual(check_replacements(original, pool, assignment), (5776, 212))
        with self.assertRaisesRegex(ValueError, "incumbent blocker"):
            check_replacements(original, pool, (-1,) + assignment[1:])
