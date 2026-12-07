import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from verify_hybrid_benchmarks import compare
from verify_multires_benchmarks import MULTIRES
from verify_scoreboard import PROBLEMS, ROOT

SQUARE = next(problem for problem in PROBLEMS if problem.folder == "square-26")
ARCHIVE = ROOT / MULTIRES.directory


class MultiResolutionBenchmarkTests(TestCase):
    def test_archived_certificate_and_metadata_must_match_the_rerun(self):
        with TemporaryDirectory() as folder, TemporaryDirectory() as scratch:
            folder, scratch = Path(folder), Path(scratch)
            certificate = folder / "square-26-best.txt"
            metadata = folder / "square-26.json"
            raw = (ARCHIVE / certificate.name).read_bytes()
            report = (ARCHIVE / metadata.name).read_text()

            def replay(contents):
                def run(_suite, _problem, _parent, output):
                    output.write_bytes(contents)
                    return contents
                return patch("verify_hybrid_benchmarks.run_candidate", side_effect=run)

            certificate.write_bytes(raw)
            metadata.write_text(report)
            with replay(raw):
                compare(MULTIRES, SQUARE, folder, scratch, False)

            with replay(b" " + raw):
                with self.assertRaisesRegex(ValueError, "differs from the archived bytes"):
                    compare(MULTIRES, SQUARE, folder, scratch, False)

            tampered = json.loads(report)
            tampered["multires"]["sha256"] = "0" * 64
            metadata.write_text(json.dumps(tampered, indent=2) + "\n")
            with replay(raw):
                with self.assertRaisesRegex(ValueError, "score, digest or improvement disagrees"):
                    compare(MULTIRES, SQUARE, folder, scratch, False)

            rows = raw.splitlines()
            rows[1] = rows[0]
            certificate.write_bytes(b"\n".join(rows) + b"\n")
            with replay(raw):
                with self.assertRaisesRegex(ValueError, "overlapping circles"):
                    compare(MULTIRES, SQUARE, folder, scratch, False)
