"""Try adding integer directions to the published 11-dimensional witness."""
import argparse
from itertools import islice
from pathlib import Path
from random import Random
import sys

from check_candidate import compatible, read_vectors, squared_norm, validate_angles


def trial_directions(points, seed):
    dimension = len(points[0])
    for axis in range(dimension):
        for sign in (1, -1):
            yield tuple(sign if index == axis else 0 for index in range(dimension))

    rng = Random(seed)
    while True:
        left, right = rng.choices(points, k=2)
        for left_sign, right_sign in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            yield tuple(left_sign * x + right_sign * y for x, y in zip(left, right))
        yield tuple(rng.randint(-1000, 1000) for _ in range(dimension))


def extend(points, trials, seed=0):
    directions = list(points)
    norms = [squared_norm(point) for point in directions]
    for candidate in islice(trial_directions(points, seed), trials):
        norm = squared_norm(candidate)
        if norm and all(
            compatible(candidate, norm, point, point_norm)
            for point, point_norm in zip(directions, norms)
        ):
            directions.append(candidate)
            norms.append(norm)
    return directions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=512)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    if args.trials < 0:
        parser.error("--trials must be nonnegative")
    points = read_vectors(Path(__file__).with_name("centers.txt"))
    validate_angles(points)
    result = extend(points, args.trials, args.seed)
    for point in result:
        print(*point)
    gained = len(result) - len(points)
    if gained:
        print(f"Added {gained} directions in {args.trials} trials.", file=sys.stderr)
    else:
        print(f"No extra directions found in {args.trials} trials.", file=sys.stderr)
