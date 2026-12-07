from fractions import Fraction as F
from itertools import combinations
from random import Random
import unittest

from active_milp import ActiveChoice, Ray, select


def brute_force(rays):
    candidates = []
    for i, ray in enumerate(rays):
        trials = {F(0), F(ray.limit)}
        for (a, b), (c, d) in combinations(ray.rows, 2):
            if b != d:
                step = F(c-a, b-d)
                if 0 <= step <= ray.limit:
                    trials.add(step)
        for step in trials:
            level = min(a + b*step for a, b in ray.rows)
            candidates.append((level, -i, -step))
    level, neg_index, neg_step = max(candidates)
    return -neg_index, -neg_step, level


class ActiveMilpTests(unittest.TestCase):
    def test_binary_choice_and_fractional_binding_step(self):
        rays = (Ray(2, ((0, 2), (2, -1))),
                Ray(2, ((1, 0),)),
                Ray(1, ((0, 2), (2, -1))))
        self.assertEqual(select(rays), ActiveChoice(0, F(2, 3), F(4, 3), (0, 1)))

    def test_identical_parallel_and_zero_bound(self):
        rays = (Ray(2, ((-1, 0), (0, 0), (-1, 0))),
                Ray(0, ((-1, -7), (2, 0))))
        self.assertEqual(select(rays), ActiveChoice(0, F(0), F(-1), (0, 2)))

    def test_signed_rational_envelopes_against_exhaustive_intersections(self):
        rng = Random(13)
        for case in range(48):
            with self.subTest(case=case):
                rays = tuple(
                    Ray(F(rng.randrange(6), rng.randrange(1, 5)),
                        tuple((F(rng.randrange(-10, 11), rng.randrange(1, 5)),
                               F(rng.randrange(-10, 11), rng.randrange(1, 5)))
                              for _ in range(rng.randrange(1, 9))))
                    for _ in range(rng.randrange(1, 6))
                )
                result = select(rays)
                self.assertEqual((result.ray, result.step, result.margin), brute_force(rays))
                selected = rays[result.ray]
                self.assertTrue(0 <= result.step <= selected.limit)
                self.assertTrue(result.binding)
                self.assertTrue(all(a + b*result.step >= result.margin
                                    for a, b in selected.rows))

    def test_caps_and_invalid_models(self):
        one = Ray(1, ((0, 1),))
        for rays, caps in (((), {}), ((one, one), {"max_rays": 1}),
                           ((Ray(1, ((0, 1), (2, 3))),), {"max_rows": 1}),
                           ((Ray(1, ()),), {}), ((Ray(-1, ((0, 1),)),), {})):
            with self.subTest(rays=rays, caps=caps), self.assertRaises(ValueError):
                select(rays, **caps)


if __name__ == "__main__":
    unittest.main()
