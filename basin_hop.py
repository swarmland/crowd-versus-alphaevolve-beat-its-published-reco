"""Retain exact-certified basin alternatives by reproducible geometric novelty."""
import argparse
from fractions import Fraction
from functools import partial
from itertools import zip_longest
import json
from pathlib import Path
from random import Random
import sys

from elite_search import Elite, initial_witness, ranked, refine
from parallel_search import certify_result
from verify_scoreboard import PROBLEMS, ROOT

FEATURE_SCALE = 10**24


def features(problem, certificate):
    rows = [tuple(map(Fraction, row.split())) for row in certificate.decode("utf-8").splitlines()]
    if problem == "autoconvolution":
        mass = sum(height for height, in rows)
        normalized = [(height / mass,) for height, in rows]
    elif problem == "kissing-11":
        normalized = []
        for row in rows:
            scale = max(map(abs, row))
            normalized.append(tuple(x / scale for x in row))
        normalized.sort()
    elif problem in ("rectangle-21", "heilbronn-13"):
        x0 = min(row[0] for row in rows)
        y0 = min(row[1] for row in rows)
        scale = (max(max(row[i] for row in rows) - min(row[i] for row in rows) for i in (0, 1))
                 if problem == "heilbronn-13" else 1)
        normalized = sorted(((row[0]-x0)/scale, (row[1]-y0)/scale, *row[2:]) for row in rows)
    else:
        normalized = sorted(rows)
    return tuple(round(x * FEATURE_SCALE) for row in normalized for x in row)


def distance(left, right):
    return sum(abs(a-b) for a, b in zip_longest(left, right, fillvalue=0))


def diversify(entries, capacity, minimize, fingerprint):
    ordered = ranked(entries, len(entries), minimize)
    points = {candidate.digest: fingerprint(candidate.certificate) for candidate in ordered}
    selected = [ordered.pop(0)]
    while ordered and len(selected) < capacity:
        distances = [min(distance(points[candidate.digest], points[entry.digest]) for entry in selected)
                     for candidate in ordered]
        index = max(range(len(ordered)), key=distances.__getitem__)
        if distances[index] == 0:
            break
        selected.append(ordered.pop(index))
    return selected


def hop(initial, seed, hops, capacity, minimize, fingerprint, refine_one):
    rng = Random(seed)
    archive = [initial]
    for _ in range(hops):
        parent = rng.choice(archive)
        candidate = refine_one((rng.getrandbits(64), parent))
        if candidate is not None:
            archive = diversify(archive + [candidate], capacity, minimize, fingerprint)
    return archive


def main():
    names = {problem.folder: problem for problem in PROBLEMS}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("problem", choices=names)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--hops", type=int, default=3)
    parser.add_argument("--budget", type=int, default=16, help="Local refinement proposals per hop.")
    parser.add_argument("--capacity", type=int, default=4)
    args = parser.parse_args()
    if min(args.hops, args.budget) < 0 or args.capacity < 1:
        parser.error("hops and budget must be nonnegative and capacity positive")

    problem = names[args.problem]
    repair = ROOT / "runs" / "repair" / f"{problem.folder}-best.txt"
    parent = args.parent or (repair if repair.is_file() else initial_witness(problem))
    certify = partial(certify_result, problem)
    initial = Elite(parent.read_bytes(), certify(parent))
    directory = ROOT / "problems" / problem.folder
    polisher = directory / "polish.py"
    refiner, extra = (polisher, ("--hop",)) if polisher.is_file() else (directory / "repair.py", ())
    archive = hop(initial, args.seed, args.hops, args.capacity, problem.threshold.startswith("≤"),
                  partial(features, problem.folder),
                  partial(refine, refiner=refiner, certify=certify, budget=args.budget,
                          extra_args=extra))
    report = {
        "problem": args.problem, "seed": args.seed, "hops": args.hops,
        "budget_per_hop": args.budget, "capacity": args.capacity,
        "archive": [elite.record(include_certificate=False) for elite in archive],
    }
    print(json.dumps(report, indent=2), file=sys.stderr)
    sys.stdout.buffer.write(archive[0].certificate)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ZeroDivisionError) as error:
        sys.exit(f"basin search failed: {error}")
