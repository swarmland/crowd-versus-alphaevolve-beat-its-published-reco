"""Round angular contact moments and exactly polish kissing insertion rays."""

import argparse
from fractions import Fraction
from pathlib import Path
from random import Random
import sys

from check_candidate import read_vectors, squared_norm, validate_angles
from seeded_search import certify_trial, dot

sys.path.append(str(Path(__file__).resolve().parents[2]))
from contact_moments import contact_signs
from rational_polish import polish


def rounded_rays(ray, incumbent, rng):
    norm = squared_norm(ray)
    adjacent = sorted(incumbent,
                      key=lambda entry: Fraction(max(0, dot(ray, entry[0]))**2, entry[1]),
                      reverse=True)[:8]
    gradients = []
    for point, point_norm in adjacent:
        product = max(0, dot(ray, point))
        gradients.append(tuple(2*x - 8*Fraction(product * y, point_norm)
                               for x, y in zip(ray, point, strict=True)))
    extent = max(map(abs, ray))

    def quality(point):
        squared = squared_norm(point)
        if not squared:
            return None
        return min(Fraction(1, 4) - Fraction(max(0, dot(point, blocker))**2,
                                           squared * blocker_norm)
                   for blocker, blocker_norm in adjacent)

    for signs in contact_signs(gradients, rng, rounds=4):
        projection = Fraction(dot(ray, signs), norm)
        axis = tuple(extent * (sign - projection * value)
                     for value, sign in zip(ray, signs, strict=True))

        def point(step):
            return tuple(value + step * delta for value, delta in zip(ray, axis, strict=True))

        gain = polish(lambda step: quality(point(step)), 0, Fraction(1, 2),
                      budget=8, levels=5, maximize=True)
        yield point(gain.step)


def search(parent, seed, budget):
    if not parent:
        raise ValueError("expected at least one initial direction")
    validate_angles(parent)
    result = list(parent)
    incumbent = [(vector, squared_norm(vector)) for vector in parent]
    rng = Random(seed)
    dimension = len(parent[0])
    for _ in range(budget):
        ray = tuple(rng.randint(-1024, 1024) for _ in range(dimension))
        if not any(ray):
            continue
        for point in rounded_rays(ray, incumbent, rng):
            extent = max(map(abs, point))
            normalized = tuple(Fraction(value, extent) for value in point)
            trial = certify_trial(normalized, incumbent, scale=10**13)
            if trial is not None:
                result.append(trial)
                incumbent.append((trial, squared_norm(trial)))
                break
    return result if len(result) > len(parent) else parent


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    try:
        parent = read_vectors(args.parent)
        best = search(parent, args.seed, args.budget)
        validate_angles(best)
    except (OSError, ValueError) as error:
        parser.exit(1, f"invalid kissing witness: {error}\n")
    print(f"Exact count {len(best)} versus MILP parent {len(parent)}.", file=sys.stderr)
    for point in best:
        print(*point)
