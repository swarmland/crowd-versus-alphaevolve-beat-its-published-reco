"""Resume deterministic generations of exact-certified certificate refinement."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from fcntl import LOCK_EX, LOCK_NB, flock
from fractions import Fraction
from functools import partial
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory

from parallel_search import certify_result
from verify_scoreboard import PROBLEMS, ROOT, run_winner

SCHEMA = 1


@dataclass(frozen=True)
class Elite:
    certificate: bytes
    score: Fraction

    @property
    def digest(self):
        return sha256(self.certificate).hexdigest()

    def record(self, include_certificate=True):
        record = {"score": str(self.score), "sha256": self.digest}
        if include_certificate:
            record["certificate"] = self.certificate.decode("utf-8")
        return record


def ranked(entries, capacity, minimize):
    unique = {entry.digest: entry for entry in entries}
    return sorted(unique.values(), key=lambda entry: (
        entry.score if minimize else -entry.score, entry.digest,
    ))[:capacity]


def load_checkpoint(path, settings, certify):
    saved = json.loads(path.read_text())
    if saved["schema"] != SCHEMA or saved["settings"] != settings:
        raise ValueError("checkpoint settings differ from this run")
    generation = saved["generation"]
    archive = saved["elites"]
    if type(generation) is not int or generation < 0 or not 0 < len(archive) <= settings["capacity"]:
        raise ValueError("invalid checkpoint generation or archive size")

    entries = []
    with TemporaryDirectory() as directory:
        sample = Path(directory) / "candidate.txt"
        for record in archive:
            certificate = record["certificate"].encode("utf-8")
            if sha256(certificate).hexdigest() != record["sha256"]:
                raise ValueError("checkpoint certificate digest mismatch")
            sample.write_bytes(certificate)
            entry = Elite(certificate, certify(sample))
            if entry.record() != record:
                raise ValueError("checkpoint exact score mismatch")
            entries.append(entry)
    if ranked(entries, settings["capacity"], settings["minimize"]) != entries:
        raise ValueError("checkpoint archive is duplicated or out of order")
    return generation, entries


def save_checkpoint(path, settings, generation, elites):
    report = {
        "schema": SCHEMA,
        "settings": settings,
        "generation": generation,
        "elites": [elite.record() for elite in elites],
    }
    with NamedTemporaryFile("w", dir=path.parent, prefix=f".{path.name}.",
                            encoding="utf-8", delete=False) as handle:
        temporary = Path(handle.name)
        try:
            json.dump(report, handle, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
            handle.close()
            os.replace(temporary, path)
        finally:
            if temporary.exists():
                temporary.unlink()


@contextmanager
def lock_checkpoint(path):
    with path.with_name(f".{path.name}.lock").open("a") as lock:
        try:
            flock(lock, LOCK_EX | LOCK_NB)
        except BlockingIOError as error:
            raise ValueError(f"another process is updating {path}") from error
        yield


def child_seed(seed, generation, trial):
    token = f"{seed}:{generation}:{trial}".encode("ascii")
    return int.from_bytes(sha256(token).digest()[:8], "big")


def refine(task, *, refiner, certify, budget, extra_args=()):
    seed, parent = task
    with TemporaryDirectory() as directory:
        parent_path = Path(directory) / "parent.txt"
        candidate_path = Path(directory) / "candidate.txt"
        parent_path.write_bytes(parent.certificate)
        try:
            result = subprocess.run(
                [sys.executable, "-B", str(refiner), "--parent", str(parent_path),
                 "--seed", str(seed), "--budget", str(budget), *extra_args],
                cwd=ROOT, capture_output=True, timeout=60, check=False,
            )
            if result.returncode:
                return None
            result.stdout.decode("utf-8")
            candidate_path.write_bytes(result.stdout)
            return Elite(result.stdout, certify(candidate_path))
        except (OSError, ValueError, subprocess.TimeoutExpired):
            return None


def advance(elites, generation, settings, pool, refine_task):
    seeds = [child_seed(settings["seed"], generation, index) for index in range(settings["trials"])]
    tasks = [(seed, elites[seed % len(elites)]) for seed in seeds]
    candidates = [candidate for candidate in pool.map(refine_task, tasks) if candidate is not None]
    return ranked(elites + candidates, settings["capacity"], settings["minimize"])


def initial_witness(problem):
    published = ROOT / run_winner(problem)
    if published.is_file():
        return published
    return ROOT / "problems" / problem.folder / (problem.candidate or problem.baseline)


def main():
    refiners = {problem.folder: problem for problem in PROBLEMS
                if (ROOT / "problems" / problem.folder / "refine.py").is_file()}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("problem", choices=refiners)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--generations", type=int, required=True, help="Total generations after this run.")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--trials", type=int, default=2)
    parser.add_argument("--budget", type=int, default=32)
    parser.add_argument("--capacity", type=int, default=4)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--export-best", type=Path, help="Write the best raw certificate to a new path.")
    args = parser.parse_args()
    if min(args.generations, args.budget) < 0 or min(args.trials, args.capacity, args.workers) < 1:
        parser.error("generation and budget must be nonnegative, trials, capacity and workers positive")

    problem = refiners[args.problem]
    start = initial_witness(problem)
    certificate = start.read_bytes()
    certify = partial(certify_result, problem)
    settings = {
        "problem": problem.folder,
        "seed": args.seed,
        "trials": args.trials,
        "budget": args.budget,
        "capacity": args.capacity,
        "minimize": problem.threshold.startswith("≤"),
        "initial_sha256": sha256(certificate).hexdigest(),
    }
    checkpoint = args.checkpoint
    checkpoint.parent.mkdir(parents=True, exist_ok=True)
    refiner = ROOT / "problems" / problem.folder / "refine.py"
    refine_task = partial(refine, refiner=refiner, certify=certify, budget=args.budget)
    with lock_checkpoint(checkpoint):
        if checkpoint.exists():
            generation, elites = load_checkpoint(checkpoint, settings, certify)
        else:
            generation, elites = 0, [Elite(certificate, certify(start))]
            save_checkpoint(checkpoint, settings, generation, elites)
        if args.generations < generation:
            raise ValueError(f"checkpoint is already at generation {generation}")
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            for step in range(generation + 1, args.generations + 1):
                elites = advance(elites, step, settings, pool, refine_task)
                save_checkpoint(checkpoint, settings, step, elites)

        if args.export_best:
            with args.export_best.open("xb") as output:
                output.write(elites[0].certificate)
        summary = {
            "problem": problem.folder, "generation": args.generations,
            "elite_count": len(elites), "best": elites[0].record(include_certificate=False),
        }
        print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, AttributeError, KeyError, TypeError, ValueError) as error:
        sys.exit(f"evolutionary search failed: {error}")
