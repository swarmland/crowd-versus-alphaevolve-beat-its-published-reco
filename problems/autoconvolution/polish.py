"""Polish signed convolution peaks with exact mass-preserving KKT proposals."""
import argparse
from fractions import Fraction
from pathlib import Path
from random import Random
import sys

from compare import radix_score
from hybrid import quantize
from verify import convolve, integer_heights, score

from kkt_polish import solve

GRID_MASS = 10**25


def peak_lines(heights, coefficients, direction):
    mass = sum(heights)
    scale = max(map(abs, direction))
    cross = [0] * (2 * len(heights) - 1)
    for i, left in enumerate(heights):
        for j, right in enumerate(direction):
            cross[i+j] += 2 * left * right
    return [line for coefficient, derivative in zip(coefficients, cross)
            for line in ((Fraction(-coefficient, mass*mass), Fraction(-derivative, mass*scale)),
                         (Fraction(coefficient, mass*mass), Fraction(derivative, mass*scale)))]


def exact_direction(heights, coefficients, rng, limit):
    mass = sum(heights)
    active = sorted(range(len(coefficients)), key=lambda k: abs(coefficients[k]), reverse=True)[:12]
    maximum = abs(coefficients[active[0]])
    gradient = [0] * len(heights)
    for k in active:
        difference = Fraction(maximum - abs(coefficients[k]), mass*mass)
        weight = rng.randrange(500, 1501) // (1 + difference/limit)**2
        if coefficients[k] * mass < 0:
            weight = -weight
        for i in range(max(0, k-len(heights)+1), min(len(heights), k+1)):
            gradient[i] += weight * heights[k-i]
    total = sum(gradient)
    return [total - len(gradient)*value for value in gradient]


def local_transfer(heights, rng):
    start = rng.randrange(len(heights) - 7)
    donor, receiver = rng.sample(range(start, start + 8), 2)
    delta = max(1, abs(sum(heights)) // 10**rng.randrange(17, 21))
    candidate = list(heights)
    candidate[donor] -= delta
    candidate[receiver] += delta
    return candidate


def search(parent, seed, budget, hop=False):
    rng = Random(seed)
    initial = score(parent)
    mass = abs(sum(parent))
    scale = max(1, (GRID_MASS + mass - 1) // mass)
    scaled = [x * scale for x in parent]
    result = local_transfer(scaled, rng) if hop and budget and rng.randrange(3) == 0 else scaled
    exact = score(result)
    coefficients = convolve(result)
    for _ in range(budget):
        limit = Fraction(1, 10**rng.randrange(11, 23))
        direction = exact_direction(result, coefficients, rng, limit)
        extent = max(map(abs, direction))
        if not extent:
            continue
        step, _ = solve(peak_lines(result, coefficients, direction), limit,
                        curvature=Fraction(3, 4))
        if not step:
            continue
        candidate = quantize(result, [step*Fraction(value, extent) for value in direction])
        if candidate != result:
            achieved = score(candidate)
            if achieved < exact and radix_score(candidate) == achieved:
                result, exact = candidate, achieved
                coefficients = convolve(result)
    return (parent, initial) if result == scaled else (result, exact)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=16)
    parser.add_argument("--hop", action="store_true")
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    try:
        parent = integer_heights([Fraction(row) for row in args.parent.read_text().splitlines()])
        if len(parent) != 150:
            raise ValueError("expected 150 heights")
        candidate, exact = search(parent, args.seed, args.budget, args.hop)
        if radix_score(candidate) != exact:
            raise ValueError("direct and radix polish scores disagree")
        print(f"Exact polished peak reduction: {score(parent)-exact}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid witness or KKT proposal: {error}\n")
    print(*candidate, sep="\n")
