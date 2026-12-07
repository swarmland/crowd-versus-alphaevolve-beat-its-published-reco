"""Reproduce archived seed runs and verify their raw winners and scoreboard entries."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_scoreboard import PROBLEMS, ROOT, run_winner, verify

SEEDS = ("1", "2", "3")
BUDGET = "128"


def rerun(problem, workers):
    with TemporaryDirectory() as directory:
        path = Path(directory) / "winner.txt"
        result = subprocess.run(
            [sys.executable, "-B", "parallel_search.py", problem.folder,
             "--seeds", *SEEDS, "--budget", BUDGET, "--workers", str(workers),
             "--winner", str(path)],
            cwd=ROOT, capture_output=True, timeout=90, check=False,
        )
        if result.returncode != 0:
            raise ValueError(f"{problem.folder} did not run: {result.stderr.decode().strip()}")
        data = json.loads(result.stdout)
        if any(seed["status"] not in ("improved", "no_gain") for seed in data["seeds"]):
            raise ValueError(f"{problem.folder} did not certify every archived seed")
        return result.stdout, path.read_bytes() if path.exists() else None


def archive(problem, report, winner, directory, record):
    report_path = directory / f"{problem.folder}.json"
    winner_path = directory / Path(run_winner(problem)).name
    if record:
        report_path.write_bytes(report)
        if winner is not None:
            winner_path.write_bytes(winner)
        return

    if report_path.read_bytes() != report:
        raise ValueError(f"{problem.folder}: archived report disagrees with exact seed rerun")
    if winner is None:
        if winner_path.exists():
            raise ValueError(f"{problem.folder}: archived winner exists without a certified gain")
    elif winner_path.read_bytes() != winner:
        raise ValueError(f"{problem.folder}: archived winner disagrees with exact seed rerun")


def table_row(problem, report, winner):
    recorded = json.loads(report)
    best = recorded["best"]
    if (best is None) != (winner is None):
        raise ValueError(f"{problem.folder}: inconsistent winner metadata")
    if best and sha256(winner).hexdigest() != best["sha256"]:
        raise ValueError(f"{problem.folder}: winning bytes do not match the reported digest")
    result = (f"[{best['score']}]({run_winner(problem)}) from seed {best['seed']}"
              if best else "No certified gain")
    return f"| {problem.title} | [Seeds {', '.join(SEEDS)}](runs/{problem.folder}.json) | {BUDGET} | {result} |"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--record", type=Path, help="Write reports and winners to a new directory.")
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be positive")

    lines = [
        "| Problem | Seed report and certificate digests | Proposals per seed | Best certified gain |",
        "| --- | --- | ---: | --- |",
    ]
    results = []
    for problem in PROBLEMS:
        report, winner = rerun(problem, args.workers)
        lines.append(table_row(problem, report, winner))
        results.append((problem, report, winner))

    directory = args.record or ROOT / "runs"
    if args.record:
        directory.mkdir(exist_ok=False)
    for problem, report, winner in results:
        archive(problem, report, winner, directory, args.record is not None)

    table = "\n".join(lines)
    if args.record:
        print(table)
    else:
        verify(table, label="seed-runs")
        print("All five archived seed reports, winner digests and scoreboard rows reproduced.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        sys.exit(str(error))
