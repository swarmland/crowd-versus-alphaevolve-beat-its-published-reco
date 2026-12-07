"""Rerun bounded hybrid searches and certify the published results exactly."""
import argparse
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from parallel_search import certify_result
from verify_scoreboard import PROBLEMS, ROOT, verify

SEED = 1
BUDGET = 128


@dataclass(frozen=True)
class Benchmark:
    kind: str
    script: str
    parent_directory: Path
    parent_key: str
    parent_label: str
    directory: Path
    budget: int = BUDGET
    hops: int = 0
    capacity: int = 4
    strict_problems: frozenset[str] = frozenset()
    exact_replay: bool = False


HYBRID = Benchmark("hybrid", "hybrid.py", Path("runs/evolution"), "best",
                   "evolutionary", Path("runs/hybrid"))


def run_candidate(suite, problem, parent, output):
    if suite.hops:
        entry = [str(ROOT / suite.script), problem.folder,
                 "--hops", str(suite.hops), "--capacity", str(suite.capacity)]
    else:
        entry = [str(ROOT / "problems" / problem.folder / suite.script)]
    command = [sys.executable, "-B", *entry, "--parent", str(parent),
               "--seed", str(SEED), "--budget", str(suite.budget)]
    run = subprocess.run(command, cwd=ROOT, capture_output=True, timeout=90, check=False)
    if run.returncode:
        raise ValueError(f"{problem.folder}: {suite.kind} run failed: {run.stderr.decode().strip()}")
    output.write_bytes(run.stdout)
    return run.stdout


def reference_witness(suite, problem):
    record = json.loads((ROOT / suite.parent_directory / f"{problem.folder}.json").read_text())[suite.parent_key]
    path = Path(record["path"])
    resolved = (ROOT / path).resolve()
    if path.is_absolute() or not resolved.is_relative_to(ROOT):
        raise ValueError(f"{problem.folder}: reference is outside the repository")
    raw = resolved.read_bytes()
    score = certify_result(problem, resolved)
    if record["score"] != str(score) or record["sha256"] != sha256(raw).hexdigest():
        raise ValueError(f"{problem.folder}: parent report disagrees with its exact raw certificate")
    return path, raw, score


def compare(suite, problem, folder, directory, record):
    reference, reference_bytes, reference_score = reference_witness(suite, problem)
    published = suite.directory / f"{problem.folder}-best.txt"
    archived_path = folder / published.name
    candidate = directory / "candidate.txt"
    fresh_raw = run_candidate(suite, problem, ROOT / reference, candidate)
    fresh_score = certify_result(problem, candidate)
    minimize = problem.threshold.startswith("≤")
    fresh_gain = reference_score - fresh_score if minimize else fresh_score - reference_score
    if fresh_gain < 0:
        raise ValueError(f"{problem.folder}: {suite.kind} run regressed against its parent")

    if record and fresh_raw != reference_bytes:
        archived_path.write_bytes(fresh_raw)
    if archived_path.is_file():
        raw = archived_path.read_bytes()
    else:
        published, archived_path = reference, ROOT / reference
        raw = reference_bytes
    chosen_score = certify_result(problem, archived_path)
    gain = reference_score - chosen_score if minimize else chosen_score - reference_score
    if gain < 0:
        raise ValueError(f"{problem.folder}: archived {suite.kind} witness regressed")
    if problem.folder in suite.strict_problems and gain <= 0:
        raise ValueError(f"{problem.folder}: archived {suite.kind} witness must strictly improve")
    if gain > 0 and fresh_gain <= 0:
        raise ValueError(f"{problem.folder}: rerun did not reproduce a strict gain")
    if suite.exact_replay and fresh_raw != raw:
        raise ValueError(f"{problem.folder}: {suite.kind} rerun differs from the archived bytes")

    result = {
        "problem": problem.folder,
        "direction": "minimize" if minimize else "maximize",
        "seed": SEED,
        "budget": suite.budget,
        suite.parent_label: {
            "score": str(reference_score), "path": reference.as_posix(),
            "sha256": sha256(reference_bytes).hexdigest(),
        },
        suite.kind: {
            "score": str(chosen_score), "path": published.as_posix(),
            "sha256": sha256(raw).hexdigest(),
        },
        "improvement": str(gain),
    }
    if suite.hops:
        result.update(hops=suite.hops, archive_capacity=suite.capacity)
    summary_path = folder / f"{problem.folder}.json"
    text = json.dumps(result, indent=2) + "\n"
    if record:
        summary_path.write_text(text, encoding="utf-8")
    elif summary_path.read_text(encoding="utf-8") != text:
        raise ValueError(f"{problem.folder}: stored {suite.kind} score, digest or improvement disagrees with exact checks")
    return result, fresh_gain


def main(suite):
    parser = argparse.ArgumentParser(description=f"Reproduce exact {suite.kind} benchmarks.")
    parser.add_argument("--record", type=Path, help="Write exact benchmark fixtures to a new directory.")
    args = parser.parse_args()
    folder = args.record or ROOT / suite.directory
    if args.record:
        folder.mkdir(exist_ok=False)
    rows = [
        f"| Problem | Exact {suite.parent_label} score | Exact {suite.kind} score | Exact improvement |",
        "| --- | ---: | ---: | ---: |",
    ]
    gains = 0
    for problem in PROBLEMS:
        with TemporaryDirectory() as directory:
            data, fresh_gain = compare(suite, problem, folder, Path(directory), args.record is not None)
        reference, best = data[suite.parent_label], data[suite.kind]
        rows.append(
            f"| {problem.title} | [{reference['score']}]({reference['path']}) | "
            f"[{best['score']}]({best['path']}) | [{data['improvement']}]({suite.directory}/{problem.folder}.json) |"
        )
        gains += fresh_gain > 0
        if not args.record:
            print(f"{problem.folder}: exact rerun improvement {fresh_gain}", flush=True)
    if not gains:
        raise ValueError(f"the {suite.kind} benchmark did not produce any strict exact gains")
    table = "\n".join(rows)
    if args.record:
        print(table)
    else:
        verify(table, label=f"{suite.kind}-benchmarks")
        print(f"Five {suite.kind} benchmarks certified, with {gains} strict exact gains.")


def run_cli(suite):
    try:
        main(suite)
    except (KeyError, OSError, TypeError, ValueError, subprocess.TimeoutExpired) as error:
        sys.exit(str(error))


if __name__ == "__main__":
    run_cli(HYBRID)
