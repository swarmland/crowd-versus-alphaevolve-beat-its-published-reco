"""Polish normalized triangle areas using exact rational gradient subproblems."""
import argparse
from fractions import Fraction
from pathlib import Path
from random import Random
import sys

from hybrid import accept, coordinate_span, linearized_areas
from repair import perturb
from verify import normalized_area, read_points

from kkt_polish import solve

GRID = 10**24


def exact_direction(lines, rng, limit):
    active = sorted(lines, key=lambda entry: entry[0])[:8]
    minimum = active[0][0]
    weights = [rng.randrange(500, 1501) // (1 + (value-minimum)/limit)**2 for value, _ in active]
    gradient = [sum(weight*value for weight, value in zip(weights, values))
                for values in zip(*(gradient for _, gradient in active))]
    norm = max(map(abs, gradient))
    if not norm:
        return [Fraction(0)] * len(gradient)
    return [value/norm for value in gradient]


def propose(lines, rng, limit):
    direction = exact_direction(lines, rng, limit)
    model = [(level, sum(a*b for a, b in zip(gradient, direction))) for level, gradient in lines]
    step, _ = solve(model, limit, curvature=Fraction(3, 4))
    return [step*value for value in direction]


def on_grid(value):
    return Fraction(round(value*GRID), GRID)


def search(parent, seed, budget, hop=False):
    rng = Random(seed)
    result = list(parent)
    exact = normalized_area(parent)
    if exact <= 0:
        raise ValueError("parent has a degenerate triangle")

    span = coordinate_span(parent)
    if hop and budget and rng.randrange(3) == 0:
        scratch = perturb(result, rng, span)
        proposal = [(x + on_grid(a-x), y + on_grid(b-y)) for (x, y), (a, b) in zip(result, scratch)]
        try:
            score = normalized_area(proposal)
        except ValueError:
            score = 0
        if score > 0:
            result, exact = proposal, score

    x0, y0 = parent[0]

    def model(points):
        normalized = [(Fraction(x-x0, span), Fraction(y-y0, span)) for x, y in points]
        return linearized_areas(normalized)

    lines = model(result)
    for _ in range(budget):
        displacement = [on_grid(value*span) for value in
                        propose(lines, rng, Fraction(1, 10**rng.randrange(10, 23)))]
        if not any(displacement):
            continue
        trial = [(x+displacement[2*i], y+displacement[2*i+1]) for i, (x, y) in enumerate(result)]
        candidate, achieved = accept(result, trial, exact)
        if achieved > exact:
            result, exact = candidate, achieved
            lines = model(result)
    return result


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
        parent = read_points(args.parent)
        candidate = search(parent, args.seed, args.budget, args.hop)
        print(f"Exact polished area difference: {normalized_area(candidate)-normalized_area(parent)}",
              file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid points or KKT proposal: {error}\n")
    for row in candidate:
        print(*row)
