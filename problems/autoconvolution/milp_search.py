"""Choose signed-convolution repair rays by MILP and continue peak crossings."""

import argparse
from fractions import Fraction
from pathlib import Path
from random import Random
import sys

from compare import radix_score
from hybrid import quantize
from map_search import polish_step, signed_peak
from polish import exact_direction
from verify import convolve, integer_heights, score

from active_milp import Ray, select
from contact_homotopy import continue_intersection

GRID_MASS = 10**34


def propose(heights, samples, rng, limit, *, crossing_point=continue_intersection):
    active = sorted(range(len(samples)), key=lambda k: abs(samples[k]), reverse=True)[:8]
    directions = []
    models = []
    for _ in range(4):
        axis = exact_direction(heights, samples, rng, limit)
        extent = max(map(abs, axis))
        if not extent:
            continue
        endpoint = quantize(heights, [limit * Fraction(value, extent) for value in axis])
        delta = [end - current for end, current in zip(endpoint, heights, strict=True)]
        directions.append(delta)
        models.append([signed_peak(heights, delta, i, samples[i]) for i in active])
    if not directions:
        return heights

    rays = tuple(Ray(1, tuple((-a, -b) for a, b, _ in model)) for model in models)
    choice = select(rays)
    t = polish_step(models[choice.ray], crossing_point=crossing_point,
                    provisional=choice.step)
    mass = sum(heights)
    return quantize(heights, [t * Fraction(delta, mass) for delta in directions[choice.ray]])


def search(parent, seed, budget):
    initial = exact = score(parent)
    rng = Random(seed)
    mass = sum(parent)
    scale = max(1, (GRID_MASS + abs(mass) - 1) // abs(mass))
    if mass < 0:
        scale = -scale
    result = [height * scale for height in parent]
    samples = convolve(result)
    for _ in range(budget):
        limit = Fraction(1, 10**rng.randrange(11, 27))
        candidate = propose(result, samples, rng, limit)
        if candidate == result:
            continue
        certified = score(candidate)
        if certified < exact and radix_score(candidate) == certified:
            result, exact = candidate, certified
            samples = convolve(result)
    return (result, exact) if exact < initial else (parent, initial)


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
        best, exact = search(parent, args.seed, args.budget)
        print(f"Exact MILP and homotopy peak reduction: {score(parent) - exact}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid witness or peak refinement: {error}\n")
    print(*best, sep="\n")
