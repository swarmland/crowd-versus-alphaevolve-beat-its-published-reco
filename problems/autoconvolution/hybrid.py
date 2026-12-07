"""Refine signed convolution peaks using a gradient direction and bounded LP."""
import argparse
from fractions import Fraction
from math import exp, fsum, hypot
from pathlib import Path
from random import Random
import sys

from compare import radix_score
from verify import convolve, integer_heights, score

sys.path.append(str(Path(__file__).resolve().parents[2]))
from hybrid_lp import maximize_lower_envelope

GRID_REFINEMENT = 1000


def variation(heights, direction):
    coefficients = [0.0] * (2 * len(heights) - 1)
    for i, left in enumerate(heights):
        for j, right in enumerate(direction):
            coefficients[i+j] += (2 * left) * right
    return coefficients


def propose(heights, rng, limit, *, curvature=0.0):
    coefficients = convolve(heights)
    active = sorted(range(len(coefficients)), key=lambda k: abs(coefficients[k]), reverse=True)[:12]
    peak = abs(coefficients[active[0]])
    gradient = [0.0] * len(heights)
    for index in active:
        value = coefficients[index]
        weight = rng.uniform(0.5, 1.5) * exp((abs(value) - peak) / limit)
        if value < 0:
            weight = -weight
        for i in range(max(0, index-len(heights)+1), min(len(heights), index+1)):
            gradient[i] += 2 * weight * heights[index-i]

    mean = fsum(gradient) / len(gradient)
    direction = [mean - value for value in gradient]
    norm = hypot(*direction)
    if not norm:
        return [0.0] * len(heights)
    direction = [value / norm for value in direction]
    slopes = variation(heights, direction)
    lines = [line for value, slope in zip(coefficients, slopes)
             for line in ((-value, -slope), (value, slope))]
    step, _ = maximize_lower_envelope(lines, limit, curvature=curvature)
    return [step * value for value in direction]


def quantize(heights, normalized_change):
    mass = sum(heights)
    changes = [round(value * mass) for value in normalized_change]
    pivot = max(range(len(changes)), key=lambda index: abs(changes[index]))
    changes[pivot] -= sum(changes)
    return [height + change for height, change in zip(heights, changes)]


def search(heights, seed, budget, *, curvature=0.0, grid_scale=GRID_REFINEMENT):
    rng = Random(seed)
    original = heights
    initial = reference = score(heights)
    # Scaling preserves the exact score and allows finer integer transfers.
    heights = [height * grid_scale for height in heights]
    mass = sum(heights)
    for _ in range(budget):
        change = propose([height / mass for height in heights], rng, 10 ** rng.uniform(-13, -4),
                         curvature=curvature)
        candidate = quantize(heights, change)
        if candidate != heights:
            achieved = score(candidate)
            if achieved < reference:
                heights, reference = candidate, achieved
    return (heights, reference) if reference < initial else (original, initial)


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
        if radix_score(candidate) != exact:
            raise ValueError("direct and radix scores disagree")
        print(f"Exact squared-mass-normalized peak reduction: {score(parent) - exact}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid parent or refinement: {error}\n")
    print(*candidate, sep="\n")
