"""Rerun bounded hybrid searches and certify the published results exactly."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from parallel_search import certify_result
from verify_scoreboard import PROBLEMS, ROOT, verify

EVOLUTION = Path("runs/evolution")
HYBRID = Path("runs/hybrid")
SEED = 1
BUDGET = 128


def run_candidate(problem, parent, output):
    script = ROOT / "problems" / problem.folder / "hybrid.py"
    run = subprocess.run(
        [sys.executable, "-B", str(script), "--parent", str(parent),
         "--seed", str(SEED), "--budget", str(BUDGET)],
        cwd=ROOT, capture_output=True, timeout=90, check=False,
    )
    if run.returncode:
        raise ValueError(f"{problem.folder}: hybrid run failed: {run.stderr.decode().strip()}")
    output.write_bytes(run.stdout)
    return run.stdout


def compare(problem, folder, directory, record):
    reference = EVOLUTION / f"{problem.folder}-best.txt"
    reference_bytes = (ROOT / reference).read_bytes()
    reference_score = certify_result(problem, ROOT / reference)
    published = HYBRID / f"{problem.folder}-best.txt"
    archived_path = folder / published.name
    candidate = directory / "candidate.txt"
    fresh_raw = run_candidate(problem, ROOT / reference, candidate)
    fresh_score = certify_result(problem, candidate)
    minimize = problem.threshold.startswith("≤")
    fresh_gain = reference_score - fresh_score if minimize else fresh_score - reference_score
    if fresh_gain < 0:
        raise ValueError(f"{problem.folder}: hybrid run regressed against the archive")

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
        raise ValueError(f"{problem.folder}: archived hybrid witness regressed")
    if gain > 0 and fresh_gain <= 0:
        raise ValueError(f"{problem.folder}: rerun did not reproduce a strict gain")

    result = {
        "problem": problem.folder,
        "direction": "minimize" if minimize else "maximize",
        "seed": SEED,
        "budget": BUDGET,
        "evolutionary": {
            "score": str(reference_score), "path": reference.as_posix(),
            "sha256": sha256(reference_bytes).hexdigest(),
        },
        "hybrid": {
            "score": str(chosen_score), "path": published.as_posix(),
            "sha256": sha256(raw).hexdigest(),
        },
        "improvement": str(gain),
    }
    summary_path = folder / f"{problem.folder}.json"
    text = json.dumps(result, indent=2) + "\n"
    if record:
        summary_path.write_text(text, encoding="utf-8")
    elif summary_path.read_text(encoding="utf-8") != text:
        raise ValueError(f"{problem.folder}: stored hybrid score, digest or improvement disagrees with exact checks")
    return result, fresh_gain


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, help="Write exact benchmark fixtures to a new directory.")
    args = parser.parse_args()
    folder = args.record or ROOT / HYBRID
    if args.record:
        folder.mkdir(exist_ok=False)
    rows = [
        "| Problem | Exact evolutionary score | Exact hybrid score | Exact improvement |",
        "| --- | ---: | ---: | ---: |",
    ]
    gains = 0
    for problem in PROBLEMS:
        with TemporaryDirectory() as directory:
            data, fresh_gain = compare(problem, folder, Path(directory), args.record is not None)
        reference, best = data["evolutionary"], data["hybrid"]
        rows.append(
            f"| {problem.title} | [{reference['score']}]({reference['path']}) | "
            f"[{best['score']}]({best['path']}) | [{data['improvement']}]({HYBRID}/{problem.folder}.json) |"
        )
        gains += fresh_gain > 0
        if not args.record:
            print(f"{problem.folder}: exact rerun improvement {fresh_gain}", flush=True)
    if not gains:
        raise ValueError("the hybrid benchmark did not produce any strict exact gains")
    table = "\n".join(rows)
    if args.record:
        print(table)
    else:
        verify(table, label="hybrid-benchmarks")
        print(f"Five hybrid benchmarks certified, with {gains} strict exact gains.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        sys.exit(str(error))
