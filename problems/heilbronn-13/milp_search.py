"""Choose Heilbronn repair rays by MILP and continue active area intersections."""

import argparse
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from random import Random
import sys

from hybrid import coordinate_span, linearized_areas
from map_search import polish_step, shifted
from polish import exact_direction
from verify import lower_chain, normalized_area, read_points

from active_milp import Ray, select
from contact_homotopy import continue_intersection

GRID = 10**34
STEP_GRID = 1 << 96


def refine(points, lines, active, hull, triples, rng, limit):
    directions = []
    ray_models = []
    for _ in range(4):
        vector = exact_direction(lines, rng, limit)
        delta = tuple(Fraction(round(value * limit * GRID), GRID) for value in vector)
        directions.append(tuple(zip(delta[::2], delta[1::2], strict=True)))
        ray_models.append(Ray(1, tuple(
            (lines[i][0], sum(a*b for a, b in zip(lines[i][1], delta, strict=True)))
            for i in active
        )))
    choice = select(tuple(ray_models))
    direction = directions[choice.ray]
    contact = polish_step(points, direction, [triples[i] for i in active], hull,
                          crossing_point=continue_intersection, provisional=choice.step)
    t = Fraction(round(contact * STEP_GRID), STEP_GRID)
    return shifted(points, direction, t)


def search(parent, seed, budget):
    initial = best = normalized_area(parent)
    if initial <= 0:
        raise ValueError("parent has a degenerate triangle")
    rng = Random(seed)
    ox, oy = parent[0]
    span = coordinate_span(parent)
    points = tuple(((x-ox)/span, (y-oy)/span) for x, y in parent)
    triples = tuple(combinations(range(len(points)), 3))
    lines = linearized_areas(points)
    for _ in range(budget):
        active = sorted(range(len(lines)), key=lambda i: lines[i][0])[:8]
        ordered = sorted(points)
        hull = tuple(points.index(point) for point in
                     lower_chain(ordered) + lower_chain(reversed(ordered)))
        limit = Fraction(1, 10**rng.randrange(11, 30))
        trial = refine(points, lines, active, hull, triples, rng, limit)
        if trial == points:
            continue
        try:
            exact = normalized_area(trial)
        except ValueError:
            continue
        if exact > best:
            points, best = trial, exact
            lines = linearized_areas(points)
    if best > initial:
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
        best = search(parent, args.seed, args.budget)
        print(f"Exact MILP and homotopy area gain: {normalized_area(best) - normalized_area(parent)}",
              file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid points or refinement: {error}\n")
    for point in best:
        print(*point)
