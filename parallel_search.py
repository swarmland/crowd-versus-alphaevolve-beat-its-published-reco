"""Run fixed search seeds concurrently and rank only exact certified gains."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from fractions import Fraction
from functools import partial
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from typing import Optional

from verify_scoreboard import PROBLEMS, ROOT, baseline_score, candidate_score, score


@dataclass(frozen=True)
class Trial:
    seed: int
    status: str
    score: Optional[Fraction] = None
    certificate: bytes = b""

    def report(self):
        fields = {"seed": self.seed, "status": self.status}
        if self.score is not None:
            fields["score"] = str(self.score)
            fields["sha256"] = sha256(self.certificate).hexdigest()
        return fields


def run_seed(seed, *, budget, solver, certify, reference, minimize):
    command, budget_flag = solver
    try:
        result = subprocess.run(
            [sys.executable, "-B", str(command), "--seed", str(seed), budget_flag, str(budget)],
            cwd=ROOT, capture_output=True, timeout=60, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return Trial(seed, "worker_failed")
    if result.returncode:
        return Trial(seed, "worker_failed")

    with TemporaryDirectory() as directory:
        path = Path(directory) / "candidate.txt"
        path.write_bytes(result.stdout)
        try:
            achieved = certify(path)
        except ValueError:
            return Trial(seed, "rejected")

    improved = achieved < reference if minimize else achieved > reference
    return Trial(seed, "improved" if improved else "no_gain", achieved, result.stdout)


def run_batch(problem, seeds, budget, workers, solver, certify, reference, minimize):
    search = partial(run_seed, budget=budget, solver=solver, certify=certify,
                     reference=reference, minimize=minimize)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        trials = list(pool.map(search, sorted(seeds)))

    accepted = [trial for trial in trials if trial.status == "improved"]
    winner = min(accepted, key=lambda trial: (
        trial.score if minimize else -trial.score, trial.seed,
    ), default=None)
    return {
        "problem": problem,
        "budget_per_seed": budget,
        "reference": str(reference),
        "direction": "minimize" if minimize else "maximize",
        "seeds": [trial.report() for trial in trials],
        "best": winner.report() if winner else None,
    }, winner.certificate if winner else b""


def available_solvers():
    solvers = {}
    for problem in PROBLEMS:
        folder = ROOT / "problems" / problem.folder
        path = folder / "seeded_search.py"
        if path.is_file():
            solvers[problem.folder] = problem, (path, "--budget")
        elif problem.folder == "kissing-11":
            solvers[problem.folder] = problem, (folder / "search.py", "--trials")
    return solvers


def certify_result(problem, path):
    if problem.folder == "kissing-11":
        with Path(path).open() as stream:
            width = len(stream.readline().split())
        if width == 22:
            return score(["problems/kissing-11/multires_search.py", "--verify", str(path)],
                         r"^K\(11\) >= (\d+);")
        return score(["problems/kissing-11/check_candidate.py", "--score-only", str(path)],
                     problem.baseline_pattern)
    return candidate_score(problem, path, any_improvement=True)


def main():
    solvers = available_solvers()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("problem", choices=solvers)
    parser.add_argument("--seeds", type=int, nargs="+", required=True)
    parser.add_argument("--budget", type=int, default=128)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--winner", type=Path, help="Write a new file only if an exact gain is certified.")
    args = parser.parse_args()
    if args.budget < 0 or args.workers < 1 or len(set(args.seeds)) != len(args.seeds):
        parser.error("need a nonnegative budget, positive worker count and unique seeds")
    if args.winner and args.winner.exists():
        parser.error("--winner needs a path to a new file")

    problem, solver = solvers[args.problem]
    certify = partial(certify_result, problem)
    try:
        reference = (certify(ROOT / "problems" / problem.folder / problem.candidate)
                     if problem.candidate else baseline_score(problem))
        report, winner = run_batch(
            problem.folder, args.seeds, args.budget, args.workers, solver, certify,
            reference, problem.threshold.startswith("≤"),
        )
        if args.winner and winner:
            with args.winner.open("xb") as output:
                output.write(winner)
    except (OSError, ValueError) as error:
        parser.exit(1, f"parallel search failed: {error}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
