"""Propose seeded disk moves and exactly certify the perimeter and the gain."""
import argparse
from fractions import Fraction
from math import hypot, isfinite
from pathlib import Path
from random import Random
import sys

from verify import check, disjoint, read_circles, semiperimeter

SCALE = 10**12


def certify_move(proposal, current, others, scale=SCALE):
    if not all(isfinite(value) for value in proposal):
        return current
    disk = tuple(Fraction(round(value * scale), scale) for value in proposal)
    if (disk[2] > current[2] and semiperimeter(others + [disk]) <= 2
            and all(disjoint(disk, other) for other in others)):
        return disk
    return current


def proposed_radius(x, y, current_radius, others):
    low_x = min(u - r for u, v, r in others)
    high_x = max(u + r for u, v, r in others)
    low_y = min(v - r for u, v, r in others)
    high_y = max(v + r for u, v, r in others)
    low = current_radius
    high = min(hypot(x - u, y - v) - radius for u, v, radius in others)
    if high <= low:
        return high
    for _ in range(32):
        radius = (low + high) / 2
        width = max(high_x, x + radius) - min(low_x, x - radius)
        height = max(high_y, y + radius) - min(low_y, y - radius)
        if width + height <= 2:
            low = radius
        else:
            high = radius
    return min(low, high) - 2 / SCALE


def search(circles, seed, budget):
    rng = Random(seed)
    result = list(circles)
    for _ in range(budget):
        index = rng.randrange(len(result))
        current = result[index]
        others = result[:index] + result[index + 1:]
        x, y, radius = map(float, current)
        width = 10 ** rng.uniform(-10, -4)
        x += rng.uniform(-width, width)
        y += rng.uniform(-width, width)
        proposed = proposed_radius(x, y, radius, [tuple(map(float, disk)) for disk in others])
        result[index] = certify_move((x, y, proposed), current, others)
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
