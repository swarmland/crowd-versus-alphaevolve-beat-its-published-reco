from functools import partial
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from elite_search import Elite, initial_witness, load_checkpoint, save_checkpoint
from merge_archives import merge
from parallel_search import certify_result
from verify_scoreboard import PROBLEMS


def fixture(problem, path, seed, generation, budget=4):
    source = initial_witness(problem)
    raw = source.read_bytes()
    settings = {
        "problem": problem.folder, "seed": seed, "trials": 2, "budget": budget, "capacity": 3,
        "minimize": problem.threshold.startswith("≤"), "initial_sha256": sha256(raw).hexdigest(),
    }
    save_checkpoint(path, settings, generation, [Elite(raw, certify_result(problem, source))])


class ArchiveMergeTests(unittest.TestCase):
    def test_each_problem_merges_and_revalidates(self):
        for problem in PROBLEMS:
            with self.subTest(problem=problem.folder), TemporaryDirectory() as directory:
                first, second, result = [Path(directory) / name for name in ("a", "b", "merged")]
                fixture(problem, first, seed=13, generation=1)
                fixture(problem, second, seed=4, generation=2)
                merged = merge([first, second, first])
                self.assertEqual(merge([second, first]), merged)
                settings, generation, elites = merged
                self.assertEqual((settings["seed"], generation, len(elites)), (4, 2, 1))
                save_checkpoint(result, settings, generation, elites)
                self.assertEqual(load_checkpoint(result, settings, partial(certify_result, problem)),
                                 (generation, elites))

    def test_reject_cross_problem_budget_mismatch_and_tampering(self):
        first_problem, second_problem = PROBLEMS[:2]
        with TemporaryDirectory() as directory:
            first, second = [Path(directory) / name for name in ("a", "b")]
            fixture(first_problem, first, seed=1, generation=1)
            fixture(second_problem, second, seed=2, generation=1)
            with self.assertRaisesRegex(ValueError, "incompatible"):
                merge([first, second])
            fixture(first_problem, second, seed=2, generation=1, budget=8)
            with self.assertRaisesRegex(ValueError, "incompatible"):
                merge([first, second])
            saved = json.loads(second.read_text())
            saved["elites"][0]["score"] = "594"
            second.write_text(json.dumps(saved))
            with self.assertRaisesRegex(ValueError, "exact score mismatch"):
                merge([first, second])
