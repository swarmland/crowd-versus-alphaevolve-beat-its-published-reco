from itertools import combinations
from pathlib import Path
import unittest

from algebraic_604 import additions, construct, positive, read, support_layers, verify


class AlgebraicKissingTests(unittest.TestCase):
    def test_radical_sign_exact(self):
        for a, b in ((3, -2), (-4, 3), (0, 1), (1, 0)):
            self.assertTrue(positive(a, b))
            self.assertFalse(positive(-a, -b))
        self.assertFalse(positive(0, 0))

    def test_layer_covers_are_disjoint_and_cover_pairs_once(self):
        layers = support_layers()
        self.assertEqual(len(layers), 3)
        self.assertEqual(len({triple for layer in layers for triple in layer}), 24)
        for layer in layers:
            self.assertEqual(len(layer), 8)
            self.assertEqual(len({edge for triple in layer for edge in combinations(triple, 2)}), 24)

    def test_reproduced_count_and_bounded_extensions(self):
        vectors = construct()
        self.assertEqual(verify(vectors), 604)
        self.assertEqual(read(Path(__file__).with_name("algebraic-604.txt")), vectors)
        self.assertEqual(additions(vectors), (vectors, 5382))
        with self.assertRaisesRegex(ValueError, "distinct"):
            verify(vectors + [vectors[0]])

    def test_same_norm_distinct_but_too_close_is_rejected(self):
        a = ((6, 0),) + ((0, 0),) * 10
        b = ((0, 4), (0, 1), (0, 1)) + ((0, 0),) * 8
        with self.assertRaisesRegex(ValueError, "angle below"):
            verify([a, b])


if __name__ == "__main__":
    unittest.main()
