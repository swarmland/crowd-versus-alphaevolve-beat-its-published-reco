from unittest import TestCase

from algebraic_604 import product_in_ring
from multires_search import compatible
from orbit_search import expand, improve_orbits, representative, self_compatible, weight


def ray(*coordinates):
    return tuple(coordinates) + ((0, 0),) * (11 - len(coordinates))


class SignOrbitTests(TestCase):
    def test_signed_orbit_is_deduplicated_by_exact_ray_representative(self):
        base = ray((1, 0), (1, 0), (1, 0), (1, 0))
        self.assertEqual(weight(base), 16)
        rows = tuple(expand(base))
        self.assertEqual(len(set(rows)), 16)
        self.assertTrue(all(representative(rotated)==base for rotated in rows))
        self.assertTrue(self_compatible(base, product_in_ring(base,base)))
        close = ray((3, 0), (1, 0))
        self.assertFalse(self_compatible(close, product_in_ring(close,close)))

    def test_aligned_pair_checks_every_signed_choice(self):
        first = ray((1, 0), (1, 0), (1, 0), (1, 0))
        second = ray((1, 0), (1, 0), (0, 0), (0, 0), (1, 0), (1, 0))
        nx, ny = product_in_ring(first,first), product_in_ring(second,second)
        self.assertTrue(compatible(first,second,nx,ny))
        self.assertTrue(all(compatible(a,b,nx,ny)
                            for a in expand(first) for b in expand(second)))

    def test_weighted_replacement_requires_a_strict_net_gain(self):
        x, y = ray((1, 0)), ray((0, 0), (1, 0))
        entries = [(u, product_in_ring(u,u), 1, 2) for u in (x,y)]
        result, _ = improve_orbits(entries, (2,), 1)
        self.assertEqual(result, ((x,y),1))
        self.assertIsNone(improve_orbits(entries, (4,), 1)[0])
        self.assertIsNone(improve_orbits(entries, (2,), 0)[0])
