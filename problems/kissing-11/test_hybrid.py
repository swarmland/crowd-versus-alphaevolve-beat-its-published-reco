from pathlib import Path
import unittest

from check_candidate import read_vectors, validate_angles
from hybrid import extend, gradient_step
from seeded_search import certify_trial, dot, unit


class HybridKissingTests(unittest.TestCase):
    def test_gradient_step_reduces_closest_cosine(self):
        normalized = [(1.0, 0.0), (-1.0, 0.0)]
        before = unit((0.7, 0.7))
        after, step = gradient_step(before, normalized, 0.3)
        self.assertGreater(step, 0)
        self.assertLess(max(dot(after, point) for point in normalized),
                        max(dot(before, point) for point in normalized))

    def test_fixture_extends_and_quantized_violation_is_rejected(self):
        parent = [(1, 0), (-1, 0)]
        added = extend(parent, seed=7, budget=32)
        self.assertGreater(len(added), len(parent))
        validate_angles(added)
        self.assertIsNone(certify_trial((0.49, 0.872), [((1, 0), 1)], 4))

    def test_archive_is_compared_as_an_exact_direction_count(self):
        root = Path(__file__).resolve().parents[2]
        archive = read_vectors(root / "runs/evolution/kissing-11-best.txt")
        candidate = extend(archive, seed=1, budget=32)
        self.assertGreaterEqual(len(candidate), len(archive))
        validate_angles(candidate)
