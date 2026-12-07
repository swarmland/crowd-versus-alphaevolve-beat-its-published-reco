"""Propose seeded float point moves and retain only exact area gains."""
import argparse
from fractions import Fraction
from math import isfinite, lcm
from pathlib import Path
from random import Random
import sys

from verify import normalized_area, read_points

PROPOSAL_SCALE = 10**12


def certify_move(points, index, proposal, scale, reference):
    if not all(isfinite(value) for value in proposal):
        return reference
    current = points[index]
    points[index] = tuple(round(value * PROPOSAL_SCALE) * (scale // PROPOSAL_SCALE)
                          for value in proposal)
    try:
        achieved = normalized_area(points)
    except ValueError:
        achieved = reference
    if achieved > reference:
        return achieved
    points[index] = current
    return reference


def search(points, seed, budget):
    rng = Random(seed)
    scale = lcm(PROPOSAL_SCALE, *(value.denominator for point in points for value in point))
    grid = [(int(x * scale), int(y * scale)) for x, y in points]
    exact = normalized_area(grid)
    for _ in range(budget):
        index = rng.randrange(len(grid))
        x, y = grid[index]
        width = 10 ** rng.uniform(-10, -3)
        proposal = x / scale + rng.uniform(-width, width), y / scale + rng.uniform(-width, width)
        exact = certify_move(grid, index, proposal, scale, exact)
    return [(Fraction(x, scale), Fraction(y, scale)) for x, y in grid]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    baseline = read_points(Path(__file__).with_name("improved-points.txt"))
    candidate = search(baseline, args.seed, args.budget)
    print(f"Exact gain: {normalized_area(candidate) - normalized_area(baseline)}", file=sys.stderr)
    for point in candidate:
        print(*point)
