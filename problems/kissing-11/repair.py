"""Remove a small angular neighborhood and repair with exact-certified SQP."""
import argparse
from pathlib import Path
from random import Random
import sys

from check_candidate import compatible, read_vectors, squared_norm, validate_angles
from hybrid import extend
from seeded_search import dot, unit


def remove_neighborhood(points, direction, count):
    chosen = set(sorted(range(len(points)), key=lambda i: dot(unit(points[i]), direction),
                        reverse=True)[:count])
    return ([point for index, point in enumerate(points) if index not in chosen],
            [point for index, point in enumerate(points) if index in chosen])


def restore_removed(repaired, removed):
    result = list(repaired)
    norms = list(map(squared_norm, result))
    for point in removed:
        norm = squared_norm(point)
        if all(compatible(point, norm, other, other_norm) for other, other_norm in zip(result, norms)):
            result.append(point)
            norms.append(norm)
    return result


def search(incumbent, seed, budget):
    rng = Random(seed)
    result = incumbent
    for start in range(0, budget, 32):
        probe = unit(tuple(rng.uniform(-1, 1) for _ in result[0]))
        kept, removed = remove_neighborhood(result, probe, min(3, len(result)-1))
        repaired = extend(kept, rng.getrandbits(64), min(32, budget-start),
                          curvature=0.75, first_direction=probe)
        complete = restore_removed(repaired, removed)
        if len(complete) >= len(result) and set(complete) != set(result):
            result = complete
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    parent = read_vectors(args.parent)
    validate_angles(parent)
    candidate = search(parent, args.seed, args.budget)
    validate_angles(candidate)
    print(f"Exact repaired direction count {len(candidate)} versus hybrid {len(parent)} "
          f"after {args.budget} proposals.", file=sys.stderr)
    for row in candidate:
        print(*row)
