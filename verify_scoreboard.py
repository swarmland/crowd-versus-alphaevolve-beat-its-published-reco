"""Recompute the public scoreboard from the published and improved certificates."""
import argparse
from dataclasses import dataclass
from difflib import unified_diff
from fractions import Fraction
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
START = "<!-- scoreboard:start -->"
END = "<!-- scoreboard:end -->"
EXACT = r"(\d+(?:/\d+)?)"


@dataclass(frozen=True)
class Problem:
    folder: str
    title: str
    threshold: str
    baseline: str
    baseline_pattern: str
    candidate: str = ""
    candidate_pattern: str = ""


PROBLEMS = (
    Problem("kissing-11", "Kissing number in 11 dimensions", "≥ 593",
            "centers.txt", rf"^K\(11\) >= {EXACT}$"),
    Problem("square-26", "26 circles in a unit square", "≥ 2.635",
            "circles.txt", rf"sum of radii = {EXACT} >=", "grown-circles.txt",
            rf"^certified radius sum = {EXACT}$"),
    Problem("rectangle-21", "21 circles in a perimeter-four rectangle", "≥ 2.365",
            "circles.txt", rf"sum of radii = {EXACT} >=", "grown-circles.txt",
            rf"^certified radius sum = {EXACT}$"),
    Problem("heilbronn-13", "13-point convex-region Heilbronn problem", "≥ 0.0309",
            "points.txt", rf"normalized minimum area = {EXACT} >=", "improved-points.txt",
            rf"^certified normalized area = {EXACT}$"),
    Problem("autoconvolution", "Signed autoconvolution", "≤ 1.4688",
            "heights.txt", rf"C3' <= {EXACT} <=", "improved-heights.txt",
            rf"^candidate witness = {EXACT}$"),
)


def score(command, pattern):
    result = subprocess.run(
        [sys.executable, "-B", *command], cwd=ROOT,
        text=True, capture_output=True, check=False,
    )
    if result.returncode:
        raise ValueError(f"{' '.join(command)} failed: {result.stderr.strip()}")
    matches = re.findall(pattern, result.stdout, flags=re.MULTILINE)
    if len(matches) != 1:
        raise ValueError(f"expected one exact score from {' '.join(command)}: {result.stdout.strip()}")
    return Fraction(matches[0])


def baseline_score(problem):
    folder = f"problems/{problem.folder}"
    return score([f"{folder}/verify.py", f"{folder}/{problem.baseline}"], problem.baseline_pattern)


def candidate_score(problem, path, any_improvement=False):
    folder = f"problems/{problem.folder}"
    if problem.folder == "autoconvolution":
        command = [f"{folder}/compare.py", "--baseline", f"{folder}/{problem.baseline}",
                   "--candidate", str(path)]
        if any_improvement:
            command.append("--any-improvement")
    else:
        command = [f"{folder}/check_candidate.py", str(path)]
    return score(command, problem.candidate_pattern or problem.baseline_pattern)


def render():
    lines = [
        "| Problem | Published 2025 threshold | Exact source witness | Verified improvement |",
        "| --- | ---: | ---: | ---: |",
    ]
    for problem in PROBLEMS:
        folder = f"problems/{problem.folder}"
        baseline = f"{folder}/{problem.baseline}"
        reference = baseline_score(problem)
        candidate_cell = "—"
        if problem.candidate:
            candidate = f"{folder}/{problem.candidate}"
            achieved = candidate_score(problem, candidate)
            candidate_cell = f"[{achieved}]({candidate})"
        lines.append(
            f"| [{problem.title}]({folder}/) | {problem.threshold} | "
            f"[{reference}]({baseline}) | {candidate_cell} |"
        )
    return "\n".join(lines)


def verify(table):
    readme = (ROOT / "README.md").read_text()
    if readme.count(START) != 1 or readme.count(END) != 1 or readme.index(START) > readme.index(END):
        raise ValueError("README.md needs one ordered pair of scoreboard markers")
    published = readme.split(START, 1)[1].split(END, 1)[0].strip()
    if published != table:
        diff = unified_diff(published.splitlines(), table.splitlines(),
                            fromfile="README.md", tofile="verified certificates", lineterm="")
        raise ValueError("README scoreboard disagrees with exact certificate checks:\n" + "\n".join(diff))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render", action="store_true", help="Print the expected Markdown table.")
    args = parser.parse_args()
    try:
        table = render()
        if args.render:
            print(table)
        else:
            verify(table)
            print("Scoreboard matches all five exact baselines and all advertised improvements.")
    except (OSError, ValueError) as error:
        sys.exit(str(error))
