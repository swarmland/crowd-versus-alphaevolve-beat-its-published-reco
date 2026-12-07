from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from verify_hybrid_benchmarks import compare
from verify_lns_benchmarks import LNS
from verify_scoreboard import PROBLEMS, ROOT


class LnsBenchmarkTests(TestCase):
    def test_recorded_tie_reuses_the_exact_kissing_source(self):
        problem = next(item for item in PROBLEMS if item.folder == "kissing-11")

        def replay(_suite, _problem, parent, output):
            data = parent.read_bytes()
            output.write_bytes(data)
            return data

        with TemporaryDirectory() as scratch:
            with patch("verify_hybrid_benchmarks.run_candidate", side_effect=replay):
                data, gain = compare(LNS, problem, ROOT / LNS.directory, Path(scratch), False)
        self.assertEqual(gain, 0)
        self.assertEqual(data["lns"], data["multires"])
        self.assertEqual(data["lns"]["score"], "604")
