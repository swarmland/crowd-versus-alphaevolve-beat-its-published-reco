"""Perturb a signed bin block and certify the full SQP repair."""
import argparse
from fractions import Fraction
from pathlib import Path
from random import Random
import sys

from compare import radix_score
from hybrid import GRID_REFINEMENT, search
from verify import integer_heights, score


def perturb(heights, rng):
    width = min(len(heights), 8)
    start = rng.randrange(len(heights) - width + 1)
    donor, recipient = rng.sample(range(start, start + width), 2)
    step = max(1, round(abs(sum(heights))*10**rng.uniform(-16, -12)))
    scratch = heights.copy()
    scratch[donor] -= step
    scratch[recipient] += step
    return scratch


def repair(parent, seed, budget):
    rng = Random(seed)
    initial = exact = score(parent)
    best = [height * GRID_REFINEMENT for height in parent]
    for start in range(0, budget, 32):
        scratch = perturb(best, rng)
        candidate, achieved = search(scratch, rng.getrandbits(64), min(32, budget-start),
                                     curvature=0.5, grid_scale=1)
        if achieved < exact and radix_score(candidate) == achieved:
            best, exact = candidate, achieved
    return (best, exact) if exact < initial else (parent, initial)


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
        candidate, exact = repair(parent, args.seed, args.budget)
        if radix_score(candidate) != exact:
            raise ValueError("direct and radix repair scores disagree")
        print(f"Exact repaired peak reduction: {score(parent) - exact}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid parent or repair: {error}\n")
    print(*candidate, sep="\n")
