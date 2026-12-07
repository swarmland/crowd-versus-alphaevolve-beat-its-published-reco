"""Continue signed peak repairs at fixed bin count with exact intersections."""

import argparse
from fractions import Fraction
from functools import cache
from pathlib import Path
from random import Random
import sys

from compare import radix_score
from map_search import midpoint_crossing
from milp_search import propose
from verify import convolve, integer_heights, score

from resolution_search import run_levels

GRID_MASS = 10**45
SCALES = tuple(Fraction(1, 10**exponent) for exponent in (9, 12, 15, 18, 21, 24, 29, 36))


def search(parent, seed, budget):
    initial = score(parent)
    mass = sum(parent)
    scale = max(1, (GRID_MASS + abs(mass) - 1) // abs(mass))
    if mass < 0:
        scale = -scale
    start = tuple(scale * value for value in parent)
    rng = Random(seed)

    @cache
    def coefficients(heights):
        return convolve(heights)

    def advance(heights, step_scale):
        return tuple(propose(heights, coefficients(heights), rng, step_scale,
                             crossing_point=midpoint_crossing))

    def certify(heights):
        direct = score(heights)
        return direct if radix_score(heights) == direct else None

    result = run_levels(start, SCALES, budget=budget, propose=advance,
                        certify=certify, maximize=False)
    if result.score < initial:
        return list(result.witness), result.score
    return parent, initial


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    try:
        parent = integer_heights([Fraction(row) for row in args.parent.read_text().splitlines()])
        if len(parent) != 150:
            raise ValueError("expected 150 heights")
        candidate, exact = search(parent, args.seed, args.budget)
        print(f"Exact multi-resolution signed peak reduction: {score(parent) - exact}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid witness or resolution: {error}\n")
    print(*candidate, sep="\n")
