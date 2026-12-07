"""Refine an explicitly supplied certified perimeter-four rectangle parent."""
import argparse
from pathlib import Path
import sys

from search import grow
from seeded_search import search
from verify import check, read_circles


def refine(parent, seed, budget):
    check(parent)
    candidate = search(parent, seed, budget)
    return grow(candidate, finest_power=min(budget, 18))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, required=True)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    try:
        parent = read_circles(args.parent)
        candidate = refine(parent, args.seed, args.budget)
        print(f"Exact radius gain: {check(candidate) - check(parent)}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid parent or refinement: {error}\n")

    for circle in candidate:
        print(*circle)
