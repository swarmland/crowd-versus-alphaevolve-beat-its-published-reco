"""Round active triangle moments and polish exact Heilbronn repair steps."""

import argparse
from fractions import Fraction
from pathlib import Path
from random import Random
import sys

from hybrid import coordinate_span, linearized_areas
from polish import exact_direction
from verify import normalized_area, read_points

from contact_moments import contact_signs
from rational_polish import polish

GRID = 10**38


def rounded_repair(points, reference, lines, rng, limit):
    active = sorted(lines, key=lambda line: line[0])[:8]
    axis = exact_direction(lines, rng, limit)
    gradients = [tuple(g * v for g, v in zip(gradient, axis, strict=True))
                 for _, gradient in active]
    best, exact = points, reference

    for signs in contact_signs(gradients, rng, rounds=4):
        delta = tuple(limit * value * (1 + Fraction(sign, 16)) for value, sign in
                      zip(axis, signs, strict=True))

        def moved(step):
            change = [Fraction(round(value * step * GRID), GRID) for value in delta]
            return tuple((x + change[2*i], y + change[2*i+1])
                         for i, (x, y) in enumerate(points))

        def certify(step):
            if not step:
                return reference
            try:
                value = normalized_area(moved(step))
            except ValueError:
                return None
            return value if value > 0 else None

        refined = polish(certify, 0, 1, budget=8, levels=5, maximize=True)
        if refined.score > exact:
            best, exact = moved(refined.step), refined.score
    return best, exact


def search(parent, seed, budget):
    initial = exact = normalized_area(parent)
    if exact <= 0:
        raise ValueError("parent has a degenerate triangle")
    rng = Random(seed)
    ox, oy = parent[0]
    span = coordinate_span(parent)
    points = tuple(((x-ox)/span, (y-oy)/span) for x, y in parent)
    lines = linearized_areas(points)
    for _ in range(budget):
        limit = Fraction(1, 10**rng.randrange(11, 30))
        candidate, score = rounded_repair(points, exact, lines, rng, limit)
        if score > exact:
            points, exact = candidate, score
            lines = linearized_areas(points)
    if exact > initial:
        return [(ox+x*span, oy+y*span) for x, y in points]
    return parent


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
        result = search(parent, args.seed, args.budget)
        print(f"Exact SDP and rational polish area gain: {normalized_area(result) - normalized_area(parent)}",
              file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid points or polished trial: {error}\n")
    for point in result:
        print(*point)
