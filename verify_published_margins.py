"""Verify exact margins against AlphaEvolve's published bounds and witnesses."""

import argparse
from fractions import Fraction
from pathlib import Path
import sys

from parallel_search import certify_result
from verify_scoreboard import EXACT, PROBLEMS, ROOT, baseline_score, score, verify

GEOMETRY = "https://arxiv.org/html/2506.13131v1"
PAPERS = {
    "kissing-11": GEOMETRY + "#A2.SS11",
    "square-26": GEOMETRY + "#A2.SS12",
    "rectangle-21": GEOMETRY + "#A2.SS13",
    "heilbronn-13": GEOMETRY + "#A2.SS10",
    "autoconvolution": "https://arxiv.org/html/2511.02864v3#S6.Thmtheorem4",
}
STRUCTURAL = {
    "kissing-11": Path("problems/kissing-11/algebraic-604.txt"),
    "autoconvolution": Path("problems/autoconvolution/fine-heights-19200.txt"),
}


def printed_value(problem):
    return problem.threshold.split()[1]


def gain(problem, achieved, reference):
    return reference - achieved if problem.threshold.startswith("≤") else achieved - reference


def candidate_score(problem, path, *, structural=False):
    if structural and problem.folder == "kissing-11":
        return score(["problems/kissing-11/algebraic_604.py", "--verify", str(path)],
                     rf"^K\(11\) >= {EXACT};")
    if structural and problem.folder == "autoconvolution":
        return score(["problems/autoconvolution/verify_fine_certificate.py", str(path), "--bins", "19200", "--packed",
                      "--companion", "problems/autoconvolution/heights.txt"],
                     rf"^Exact upper bound for C3 = {EXACT}$")
    return certify_result(problem, path)


def render():
    lines = [
        "| Problem | Printed bound | Exact source witness | Exact candidate | Margin to printed bound | Margin to source witness |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for problem in PROBLEMS:
        slug = problem.folder
        path = STRUCTURAL.get(slug, Path("runs/multires") / f"{slug}-best.txt")
        baseline = Path("problems") / slug / problem.baseline
        source, paper = baseline_score(problem), printed_value(problem)
        achieved = candidate_score(problem, ROOT / path, structural=slug in STRUCTURAL)
        lines.append(
            f"| {problem.title} | [{paper}]({PAPERS[slug]}) | [{source}]({baseline}) | [{achieved}]({path}) | "
            f"{gain(problem, achieved, Fraction(paper))} | {gain(problem, achieved, source)} |"
        )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--print", action="store_true", help="Print the source-comparison table.")
    mode.add_argument("--candidate", nargs=2, metavar=("PROBLEM", "CERTIFICATE"),
                      help="Certify and compare an individual rational witness.")
    args = parser.parse_args()
    try:
        if args.candidate:
            slug, path = args.candidate
            problem = next((item for item in PROBLEMS if item.folder == slug), None)
            if problem is None:
                raise ValueError(f"unsupported problem {slug!r}")
            source, printed = baseline_score(problem), printed_value(problem)
            candidate = candidate_score(problem, Path(path).resolve())
            print(f"Candidate exact score = {candidate}")
            print(f"Exact margin to the published {printed} bound = {gain(problem, candidate, Fraction(printed))}")
            print(f"Exact margin to the companion witness = {gain(problem, candidate, source)}")
        elif args.print:
            print(render())
        else:
            verify(render(), label="published-margins")
            print("Verified exact margins against all five printed bounds and source witnesses.")
    except (OSError, ValueError) as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
