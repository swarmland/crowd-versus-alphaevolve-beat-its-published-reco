from fractions import Fraction as F
import unittest

from basin_hop import diversify, features, hop
from elite_search import Elite


def entry(coordinate, score):
    return Elite(str(coordinate).encode(), F(score))


def fingerprint(raw):
    return (int(raw),)


class NoveltyArchiveTests(unittest.TestCase):
    def test_keeps_exact_champion_and_worse_but_farthest_basin(self):
        champion, close, far = entry(0, 12), entry(1, 11), entry(90, 8)
        self.assertEqual(diversify([close, far, champion, champion], 2, False, fingerprint),
                         [champion, far])
        self.assertEqual(diversify([far, champion, close], 2, True, fingerprint), [far, champion])

    def test_invalid_results_are_excluded_and_seed_controls_hop(self):
        parent = entry(0, 12)

        def refine_one(task):
            trial, _ = task
            return None if not trial % 2 else entry(trial % 100, 8 + trial % 7)

        first = hop(parent, 6, 8, 4, False, fingerprint, refine_one)
        self.assertEqual(first, hop(parent, 6, 8, 4, False, fingerprint, refine_one))
        self.assertGreaterEqual(first[0].score, parent.score)
        self.assertEqual(len(first), len(set(first)))
        self.assertEqual(hop(parent, 6, 8, 4, False, fingerprint, lambda _: None), [parent])

    def test_normalization_suppresses_scale_or_translation_only_changes(self):
        self.assertEqual(features("autoconvolution", b"2\n-1\n3\n"),
                         features("autoconvolution", b"20\n-10\n30\n"))
        self.assertEqual(features("rectangle-21", b"0 0 1/4\n1 0 1/4\n"),
                         features("rectangle-21", b"5 5 1/4\n6 5 1/4\n"))
        self.assertNotEqual(features("square-26", b"1/4 1/4 1/4\n"),
                            features("square-26", b"1/4 1/4 1/5\n"))
