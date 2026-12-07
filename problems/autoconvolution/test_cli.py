import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
PUBLISHED = FOLDER / "heights.txt"


def run(script, *args):
    return subprocess.run(
        [sys.executable, str(FOLDER / script), *map(str, args)],
        text=True, capture_output=True,
    )


class CommandLineTests(unittest.TestCase):
    def test_bounded_search_and_both_acceptance_modes(self):
        strong = run("compare.py")
        self.assertEqual(strong.returncode, 0, strong.stderr)
        self.assertIn("1.462205", strong.stdout)

        search = run("search.py", "--method", "exact", "--iterations", 24)
        self.assertEqual(search.returncode, 0, search.stderr)
        self.assertEqual(len(search.stdout.splitlines()), 150)
        self.assertIn("exact upper bound", search.stderr)
        with tempfile.TemporaryDirectory() as folder:
            candidate = Path(folder) / "candidate.txt"
            candidate.write_text(search.stdout)
            comparison = run("compare.py", "--any-improvement", "--candidate", candidate)
            self.assertEqual(comparison.returncode, 0, comparison.stderr)
            self.assertIn("strictly improves", comparison.stdout)
            target = run("compare.py", "--candidate", candidate)
            self.assertNotEqual(target.returncode, 0)
            self.assertIn("below 1.462205", target.stderr)

    def test_reject_non_improving_and_invalid_witnesses(self):
        tied = run("compare.py", "--any-improvement", "--candidate", PUBLISHED)
        self.assertEqual(tied.returncode, 1)
        self.assertIn("strictly improve", tied.stderr)

        with tempfile.TemporaryDirectory() as folder:
            candidate = Path(folder) / "candidate.txt"
            for contents, diagnostic in (
                ("1\n", "expected 150 heights"),
                ("1\n-1\n" + "0\n" * 148, "zero integral"),
                ("1\n" + "0\n" * 149, "strictly improve"),
            ):
                candidate.write_text(contents)
                result = run("compare.py", "--any-improvement", "--candidate", candidate)
                self.assertEqual(result.returncode, 1)
                self.assertIn(diagnostic, result.stderr)
