from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from parallel_search import run_batch


class ParallelSearchTests(unittest.TestCase):
    def run_fixture(self, seeds, budget, workers, minimize=False):
        with TemporaryDirectory() as directory:
            solver = Path(directory) / "solver.py"
            solver.write_text(
                "import sys, time\n"
                "seed, budget = int(sys.argv[2]), int(sys.argv[4])\n"
                "if seed < 0: sys.exit(7)\n"
                "if seed == 1: time.sleep(0.05)\n"
                "print('bad' if seed == 8 else seed if budget else 9)\n"
            )
            return run_batch(
                "fixture", seeds, budget, workers, (solver, "--budget"),
                lambda path: Fraction(path.read_text()), Fraction(9), minimize,
            )

    def test_rank_and_digest_match_with_parallel_workers(self):
        seeds = [11, 9, 1, 8, 12, -1]
        serial = self.run_fixture(seeds, 2, 1)
        self.assertEqual(serial, self.run_fixture(reversed(seeds), 2, 3))
        report, content = serial
        self.assertEqual(report["budget_per_seed"], 2)
        self.assertEqual(content, b"12\n")
        self.assertEqual(report["best"], {
            "seed": 12, "status": "improved", "score": "12",
            "sha256": sha256(content).hexdigest(),
        })
        self.assertEqual([trial["status"] for trial in report["seeds"]],
                         ["worker_failed", "no_gain", "rejected", "no_gain", "improved", "improved"])

    def test_empty_improvement_and_minimizing_order(self):
        report, content = self.run_fixture([9, 8, -1], 2, 2)
        self.assertIsNone(report["best"])
        self.assertEqual(content, b"")
        report, content = self.run_fixture([5, 1, 4], 2, 2, minimize=True)
        self.assertEqual(report["best"]["score"], "1")
        self.assertEqual(content, b"1\n")
