"""Try seeded disk moves and accept only exact feasible radius gains."""
import argparse
from fractions import Fraction
from math import hypot, isfinite
from pathlib import Path
from random import Random
import sys

from verify import check, contained, disjoint, read_circles

SCALE = 10**12


def certify_move(proposal, current, others, scale=SCALE):
    if not all(isfinite(value) for value in proposal):
        return current
    disk = tuple(Fraction(round(value * scale), scale) for value in proposal)
    if disk[2] > current[2] and contained(disk) and all(disjoint(disk, other) for other in others):
        return disk
    return current


def search(circles, seed, budget):
    rng = Random(seed)
    result = list(circles)
    for _ in range(budget):
        index = rng.randrange(len(result))
        current = result[index]
        others = result[:index] + result[index + 1:]
        x, y, _ = map(float, current)
        distance = 10 ** rng.uniform(-10, -4)
        x += rng.uniform(-distance, distance)
        y += rng.uniform(-distance, distance)
        clearance = min(hypot(x - float(u), y - float(v)) - float(r) for u, v, r in others)
        radius = min(x, y, 1 - x, 1 - y, clearance) - 2 / SCALE
        result[index] = certify_move((x, y, radius), current, others)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    baseline = read_circles(Path(__file__).with_name("grown-circles.txt"))
    candidate = search(baseline, args.seed, args.budget)
    print(f"Exact gain: {check(candidate) - check(baseline)}", file=sys.stderr)
    for circle in candidate:
        print(*circle)
