"""Choose weighted sign orbits by CP-SAT and certify the expanded kissing witness."""

import argparse
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import sys

from algebraic_604 import construct, product_in_ring
from frame_search import write_vectors
from multires_search import compatible, read_parent, verify
from orbit_search import (
    eligible_orbits,
    expand,
    orbit_pool,
    representative,
    weight,
)

sys.path.append(str(Path(__file__).resolve().parents[2]))
from contact_topology import select_topology


def topology(seed: int, budget: int):
    """Solve the finite graph and check every pair of expanded directions."""
    original = tuple(sorted(set(map(representative, construct()))))
    screening_limit = min(4, budget // 32)
    outside = eligible_orbits(original, orbit_pool(), screening_limit)
    candidates = original + tuple(row[0] for row in outside)
    norms = tuple(product_in_ring(ray, ray) for ray in original) + tuple(
        row[1] for row in outside
    )
    weights = tuple(map(weight, original)) + tuple(row[3] for row in outside)
    incumbent = tuple(range(len(original)))
    conflicts = tuple(
        (i, j)
        for i, j in combinations(range(len(candidates)), 2)
        if not compatible(candidates[i], candidates[j], norms[i], norms[j])
    )
    selection = select_topology(
        weights,
        conflicts=conflicts,
        incumbent=incumbent,
        seed=seed,
        budget=Fraction(budget, 256),
    )
    directions = tuple(
        ray for index in selection.selected for ray in expand(candidates[index])
    )
    exact = verify(directions)
    if exact != selection.weight:
        raise ValueError(
            "the integer objective disagrees with the expanded certificate"
        )
    return directions, selection.status, len(candidates), len(conflicts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    if args.budget < 0 or not 0 <= args.seed < 2**31:
        parser.error("expected a nonnegative budget and a seed below 2**31")
    try:
        parent = read_parent(args.parent)
        if args.budget:
            candidate, status, count, edges = topology(args.seed, args.budget)
            print(
                f"CP-SAT {status} on {count} weighted orbits with {edges} exact conflict edges.",
                file=sys.stderr,
            )
            print(
                f"Exact expanded count {len(candidate)} and parent count {len(parent)}.",
                file=sys.stderr,
            )
            if len(candidate) > len(parent):
                write_vectors(candidate)
                return
        sys.stdout.buffer.write(args.parent.read_bytes())
    except (ImportError, OSError, ValueError) as error:
        parser.exit(1, f"invalid witness or proposal setup: {error}\n")


if __name__ == "__main__":
    main()
