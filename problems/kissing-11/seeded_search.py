"""Explore float directions and certify every rounded addition with integers."""
import argparse
from math import hypot, isfinite
from pathlib import Path
from random import Random
import sys

from check_candidate import compatible, read_vectors, squared_norm, validate_angles


def unit(vector):
    norm = hypot(*vector)
    return tuple(value / norm for value in vector) if norm else vector


def dot(left, right):
    return sum(x * y for x, y in zip(left, right))


def certify_trial(proposal, existing, scale):
    if not all(isfinite(value) for value in proposal):
        return None
    rounded = tuple(round(value * scale) for value in proposal)
    norm = squared_norm(rounded)
    if norm and all(
        compatible(rounded, norm, point, point_norm) for point, point_norm in existing
    ):
        return rounded


def extend(points, seed, budget):
    rng = Random(seed)
    dimension = len(points[0])
    exact = [(point, squared_norm(point)) for point in points]
    normalized = [unit(point) for point in points]
    direction = ()
    for trial in range(budget):
        if not direction or trial % 16 == 0:
            direction = unit(tuple(rng.uniform(-1, 1) for _ in range(dimension)))

        rounded = certify_trial(direction, exact, scale=10**12)
        if rounded:
            exact.append((rounded, squared_norm(rounded)))
            normalized.append(unit(rounded))
            direction = ()
            continue

        nearest = max(normalized, key=lambda point: dot(direction, point))
        cosine = dot(direction, nearest)
        step = 0.35 / (1 + trial % 16)
        direction = unit(tuple(x - step * (y - cosine * x) for x, y in zip(direction, nearest)))
    return [point for point, _ in exact]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    points = read_vectors(Path(__file__).with_name("centers.txt"))
    validate_angles(points)
    candidate = extend(points, args.seed, args.budget)
    print(f"Direction count {len(candidate)} from {args.budget} proposals.", file=sys.stderr)
    for point in candidate:
        print(*point)
