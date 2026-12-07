"""Continue Heilbronn repair rays across exact contact resolutions."""

import argparse
from fractions import Fraction
from functools import cache
from itertools import combinations
from pathlib import Path
from random import Random
import sys

from hybrid import coordinate_span, linearized_areas
from map_search import polish_step, shifted
from polish import exact_direction
from verify import lower_chain, normalized_area, read_points

from resolution_search import run_levels

GRID = 10**44
SCALES = tuple(Fraction(1, 10**exponent) for exponent in (9, 11, 14, 17, 22, 28, 36))


def search(parent, seed, budget):
    if normalized_area(parent) <= 0:
        raise ValueError("parent has a degenerate triangle")
    if not budget:
        return parent
    rng = Random(seed)
    origin_x, origin_y = parent[0]
    span = coordinate_span(parent)
    initial = tuple(((x-origin_x)/span, (y-origin_y)/span) for x, y in parent)
    triples = tuple(combinations(range(len(initial)), 3))

    @cache
    def model(points):
        ordered = sorted(points)
        hull = tuple(points.index(point) for point in
                     lower_chain(ordered) + lower_chain(reversed(ordered)))
        return linearized_areas(points), hull

    def certify(points):
        try:
            exact = normalized_area(points)
        except ValueError:
            return None
        return exact if exact > 0 else None

    def propose(points, scale):
        lines, hull = model(points)
        if not lines:
            return None
        width = len(points) * 2
        method = rng.randrange(3)
        direction = exact_direction(lines, rng, scale)
        if method:
            index = rng.randrange(width)
            direction[index] += Fraction(rng.choice((-1, 1)), 10**(method + 1))
        delta = [Fraction(round(value * scale * GRID), GRID) for value in direction]
        motion = tuple(zip(delta[::2], delta[1::2], strict=True))
        active = sorted(range(len(lines)), key=lambda i: lines[i][0])[:8]
        step = polish_step(points, motion, [triples[i] for i in active], hull)
        return shifted(points, motion, step)

    result = run_levels(initial, SCALES, budget=budget, propose=propose,
                        certify=certify, maximize=True)
    if result.witness == initial:
        return parent
    return [(origin_x + x*span, origin_y + y*span) for x, y in result.witness]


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
        candidate = search(parent, args.seed, args.budget)
        print(f"Exact multi-resolution area gain: {normalized_area(candidate) - normalized_area(parent)}",
              file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid points or resolution: {error}\n")
    for point in candidate:
        print(*point)
