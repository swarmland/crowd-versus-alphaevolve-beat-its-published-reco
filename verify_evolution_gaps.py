"""Reproduce elite archives and compare their exact scores to the 2025 witnesses."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from parallel_search import certify_result
from verify_scoreboard import PROBLEMS, ROOT, baseline_score, verify

ARCHIVE = Path("runs/evolution")
SETTINGS = {"seed": 1, "capacity": 4, "trials": 2, "budget": 32, "generations": 2}


def run_archive(problem, path, generations, workers, winner=None):
    command = [
        sys.executable, "-B", "elite_search.py", problem.folder, "--checkpoint", str(path),
        "--generations", str(generations), "--workers", str(workers),
        "--seed", str(SETTINGS["seed"]), "--capacity", str(SETTINGS["capacity"]),
        "--trials", str(SETTINGS["trials"]), "--budget", str(SETTINGS["budget"]),
    ]
    if winner:
        command.extend(["--export-best", str(winner)])
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                            timeout=90, check=False)
    if result.returncode:
        raise ValueError(f"{problem.folder}: {result.stderr.strip()}")
    return json.loads(result.stdout)


def report(problem, directory):
    winner = directory / "winner.txt"
    uninterrupted = directory / "continuous.json"
    resumed = directory / "resumed.json"
    generation = SETTINGS["generations"]
    run_archive(problem, resumed, generation - 1, workers=1)
    split = run_archive(problem, resumed, generation, workers=3, winner=winner)
    continuous = run_archive(problem, uninterrupted, generation, workers=1)
    state = resumed.read_bytes()
    if split != continuous or state != uninterrupted.read_bytes():
        raise ValueError(f"{problem.folder}: resumed and continuous archives disagree")
    raw = winner.read_bytes()
    digest = sha256(raw).hexdigest()
    exact = certify_result(problem, winner)
    if split["best"] != {"score": str(exact), "sha256": digest}:
        raise ValueError(f"{problem.folder}: archive winner did not re-certify")

    reference_score = baseline_score(problem)
    reference_path = Path("problems") / problem.folder / problem.baseline
    best_path = ARCHIVE / f"{problem.folder}-best.txt"
    minimize = problem.threshold.startswith("≤")
    gap = reference_score - exact if minimize else exact - reference_score
    data = {
        "problem": problem.folder,
        "direction": "minimize" if minimize else "maximize",
        "run": SETTINGS,
        "checkpoint_sha256": sha256(state).hexdigest(),
        "elite_count": split["elite_count"],
        "reference": {
            "score": str(reference_score),
            "path": reference_path.as_posix(),
            "sha256": sha256((ROOT / reference_path).read_bytes()).hexdigest(),
        },
        "best": {"score": str(exact), "path": best_path.as_posix(), "sha256": digest},
        "gap": str(gap),
    }
    return data, raw


def row(problem, data):
    reference = data["reference"]
    best = data["best"]
    return (
        f"| {problem.title} | {data['direction']} | [{reference['score']}]({reference['path']}) | "
        f"[{best['score']}]({best['path']}) | [{data['gap']}]({ARCHIVE}/{problem.folder}.json) |"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, help="Write regenerated reports and winners to a new directory.")
    args = parser.parse_args()
    reports = []
    lines = [
        "| Problem | Objective | Exact 2025 witness | Archive best | Exact improvement |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for problem in PROBLEMS:
        with TemporaryDirectory() as directory:
            data, raw = report(problem, Path(directory))
        reports.append((problem, data, raw))
        lines.append(row(problem, data))

    folder = args.record or ROOT / ARCHIVE
    if args.record:
        folder.mkdir(exist_ok=False)
    for problem, data, raw in reports:
        target_report = folder / f"{problem.folder}.json"
        target_raw = folder / f"{problem.folder}-best.txt"
        expected_report = json.dumps(data, indent=2) + "\n"
        if args.record:
            target_report.write_text(expected_report, encoding="utf-8")
            target_raw.write_bytes(raw)
        else:
            if target_report.read_text(encoding="utf-8") != expected_report:
                raise ValueError(f"{problem.folder}: archived gap report disagrees with exact rerun")
            if target_raw.read_bytes() != raw:
                raise ValueError(f"{problem.folder}: raw archive winner disagrees with exact rerun")

    table = "\n".join(lines)
    if args.record:
        print(table)
    else:
        verify(table, label="evolution-gaps")
        print("All five evolutionary archives, exact gaps and publication rows verified.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        sys.exit(str(error))
