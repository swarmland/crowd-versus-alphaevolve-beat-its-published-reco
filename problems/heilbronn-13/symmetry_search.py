"""Use exact affine seeds, covariance proposals and active-area branch bounds."""
import argparse
from fractions import Fraction
from pathlib import Path
from random import Random
import sys

from hybrid import accept, coordinate_span, linearized_areas
from polish import exact_direction, on_grid
from verify import normalized_area, read_points

from active_branch import branch
from cma_proposals import minimize


def symmetric(points, rng):
    shear = rng.choice((-1, 1))
    if rng.randrange(2):
        return [(y, x+shear*y) for x, y in points]
    return [(x+shear*y, y) for x, y in points]


def normalized_offset(value):
    return Fraction(round(max(-1.0, min(1.0, value))*10**6), 10**6)


def moved(points, span, displacement):
    delta = [on_grid(value*span) for value in displacement]
    return [(x+delta[2*i], y+delta[2*i+1]) for i, (x, y) in enumerate(points)]


def search(parent, seed, budget):
    rng = Random(seed)
    initial = exact = normalized_area(parent)
    if initial <= 0:
        raise ValueError("parent has a degenerate triangle")
    result = symmetric(parent, rng)
    span = coordinate_span(result)
    for start in range(0, budget, 16):
        x0, y0 = result[0]
        points = [(Fraction(x-x0, span), Fraction(y-y0, span)) for x, y in result]
        lines = linearized_areas(points)
        limit = Fraction(1, 10**rng.randrange(11, 23))
        gradient_direction = exact_direction(lines, rng, limit)
        axis = rng.randrange(len(gradient_direction))
        primary = [(level, sum(a*b for a, b in zip(gradient, gradient_direction)))
                   for level, gradient in lines]
        secondary = [gradient[axis] for _, gradient in lines]

        def objective(offset):
            first, second = [normalized_offset(x)*limit for x in offset]
            return -min(level + a*first + b*second for (level, a), b in zip(primary, secondary))

        proposal = minimize(objective, (0, 0), 0.7, min(16, budget-start), rng.getrandbits(64))
        first, second = [normalized_offset(x)*limit for x in proposal.point]
        cma = [first*value for value in gradient_direction]
        cma[axis] += second
        active_step = branch(primary, limit, curvature=Fraction(3, 4), nodes=8).step
        active = [active_step*value for value in gradient_direction]
        center = result
        for step in (cma, active):
            result, exact = accept(result, moved(center, span, step), exact)
    return result if exact > initial else parent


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
        print(f"Exact symmetry-search area gain: {normalized_area(candidate)-normalized_area(parent)}",
              file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid points or active refinement: {error}\n")
    for point in candidate:
        print(*point)
