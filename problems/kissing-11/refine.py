"""Refine an explicitly supplied exact kissing configuration."""
import argparse
from pathlib import Path
from random import Random
import sys

from check_candidate import compatible, read_vectors, squared_norm, validate_angles
from seeded_search import extend


def replace_direction(points, norms, index, proposal):
    norm = squared_norm(proposal)
    parent_dot = sum(x * y for x, y in zip(points[index], proposal))
    if not norm or (parent_dot > 0 and parent_dot**2 == norms[index] * norm):
        return False
    if not all(
        compatible(proposal, norm, point, norms[other])
        for other, point in enumerate(points) if other != index
    ):
        return False
    points[index] = proposal
    norms[index] = norm
    return True


def refine(points, seed, budget):
    rng = Random(seed)
    changed = list(points)
    norms = list(map(squared_norm, changed))
    replacements = 0
    mutation_budget = (budget + 1) // 2
    dimension = len(changed[0])
    for _ in range(mutation_budget):
        index = rng.randrange(len(changed))
        axis = rng.randrange(dimension)
        proposal = list(changed[index])
        proposal[axis] += rng.choice((-1, 1))
        replacements += replace_direction(changed, norms, index, tuple(proposal))

    candidate = extend(changed, rng.getrandbits(64), budget - mutation_budget)
    return candidate, replacements


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, required=True)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    points = read_vectors(args.parent)
    validate_angles(points)
    candidate, replacements = refine(points, args.seed, args.budget)
    print(f"Kept {replacements} replacements and {len(candidate) - len(points)} extensions.",
          file=sys.stderr)
    for point in candidate:
        print(*point)
