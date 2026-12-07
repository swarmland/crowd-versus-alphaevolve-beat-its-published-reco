from pathlib import Path
import unittest

from hybrid import accept, linearized_areas, search
from verify import normalized_area, read_points


class HybridHeilbronnTests(unittest.TestCase):
    def test_triangle_occupying_whole_hull_has_constant_normalized_area(self):
        lines = linearized_areas([(0.0, 0.0), (2.0, 0.0), (0.0, 1.0)])
        self.assertEqual(lines, [(1.0, [0.0] * 6)])

    def test_hull_derivative_enters_normalized_triangle_gradient(self):
        lines = linearized_areas([(0.0, 0.0), (2.0, 0.0), (2.0, 1.0), (0.0, 1.0)])
        level, gradient = lines[0]
        self.assertEqual(level, 0.5)
        self.assertEqual(gradient[2], 0.125)

    def test_refinement_gate_rejects_degeneracy_and_exact_ties(self):
        points = [(i, i ** 2) for i in range(13)]
        reference = normalized_area(points)
        self.assertEqual(accept(points, [points[1]] + points[1:], reference), (points, reference))
        self.assertEqual(accept(points, [(x+1, y-2) for x, y in points], reference), (points, reference))

    def test_pinned_archive_run_has_reproducible_exact_area(self):
        root = Path(__file__).resolve().parents[2]
        initial = read_points(root / "runs/evolution/heilbronn-13-best.txt")
        result = search(initial, seed=1, budget=128)
        self.assertGreater(normalized_area(result), normalized_area(initial))
        self.assertEqual(search(initial, seed=1, budget=128), result)
