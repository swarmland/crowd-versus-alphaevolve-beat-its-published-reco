"""Use exact signed symmetries, covariance trials and bounded peak refinement."""
import argparse
from fractions import Fraction
from pathlib import Path
from random import Random
import sys

from compare import radix_score
from hybrid import quantize
from polish import exact_direction, peak_lines
from verify import convolve, integer_heights, score

from active_branch import branch
from cma_proposals import minimize

GRID_MASS = 10**30


def symmetric(heights, rng):
    sign = rng.choice((-1, 1))
    rows = reversed(heights) if rng.randrange(2) else heights
    return [sign*height for height in rows]


def normalized_offset(value):
    return Fraction(round(max(-1.0, min(1.0, value))*10**6), 10**6)


def search(parent, seed, budget):
    rng = Random(seed)
    initial = exact = score(parent)
    mass = abs(sum(parent))
    scale = max(1, (GRID_MASS+mass-1)//mass)
    result = [scale*x for x in symmetric(parent, rng)]
    for start in range(0, budget, 16):
        coefficients = convolve(result)
        limit = Fraction(1, 10**rng.randrange(11, 23))
        direction = exact_direction(result, coefficients, rng, limit)
        extent = max(map(abs, direction))
        if not extent:
            continue
        donor, recipient = rng.sample(range(len(result)), 2)
        transfer = [0]*len(result)
        transfer[donor], transfer[recipient] = -1, 1
        primary = peak_lines(result, coefficients, direction)
        secondary = [slope for _, slope in peak_lines(result, coefficients, transfer)]

        def objective(offset):
            first, second = [normalized_offset(x)*limit for x in offset]
            return -min(value + a*first + b*second for (value, a), b in zip(primary, secondary))

        proposal = minimize(objective, (0, 0), 0.7, min(16, budget-start), rng.getrandbits(64))
        first, second = [normalized_offset(x)*limit for x in proposal.point]
        cma = [first*Fraction(value, extent) + second*delta
               for value, delta in zip(direction, transfer)]
        length = branch(primary, limit, curvature=Fraction(3, 4), nodes=8).step
        active = [length*Fraction(value, extent) for value in direction]
        baseline = result
        for change in (cma, active):
            candidate = quantize(baseline, change)
            if candidate == baseline:
                continue
            achieved = score(candidate)
            if achieved < exact and radix_score(candidate) == achieved:
                result, exact = candidate, achieved
    return (result, exact) if exact < initial else (parent, initial)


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
        best, exact = search(parent, args.seed, args.budget)
        if exact != radix_score(best):
            raise ValueError("exact direct and radix comparison failed")
        print(f"Exact symmetry-search peak reduction: {score(parent)-exact}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid witness or active refinement: {error}\n")
    print(*best, sep="\n")
