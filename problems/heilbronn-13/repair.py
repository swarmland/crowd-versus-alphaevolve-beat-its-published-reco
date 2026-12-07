"""Perturb and repair limiting Heilbronn triangles with exact certification."""
import argparse
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from random import Random
import sys

from hybrid import accept, coordinate_span, search
from verify import determinant, normalized_area, read_points


def perturb(points, rng, span):
    indices = min(combinations(range(len(points)), 3),
                  key=lambda group: abs(determinant(*(points[i] for i in group))))
    selected = rng.sample(indices, 2)
    width = span * Fraction(1, 10**rng.randint(12, 16))
    scratch = list(points)
    for index in selected:
        x, y = scratch[index]
        scratch[index] = x + rng.choice((-1, 1))*width, y + rng.choice((-1, 1))*width
    return scratch


def repair(parent, seed, budget):
    rng = Random(seed)
    best, reference = parent, normalized_area(parent)
    if reference <= 0:
        raise ValueError("parent has a degenerate triangle")
    span = coordinate_span(parent)
    for start in range(0, budget, 32):
        scratch = perturb(best, rng, span)
        try:
            trial = search(scratch, rng.getrandbits(64), min(32, budget-start),
                           curvature=1.0, span=span)
        except ValueError:
            continue
        best, reference = accept(best, trial, reference)
    return best


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    try:
        parent = read_points(args.parent)
        candidate = repair(parent, args.seed, args.budget)
        print(f"Exact repaired area gain: {normalized_area(candidate) - normalized_area(parent)}",
              file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid parent or repair: {error}\n")
    for row in candidate:
        print(*row)
