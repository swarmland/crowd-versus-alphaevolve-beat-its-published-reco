"""Refine an explicitly supplied exact Heilbronn parent."""
import argparse
from pathlib import Path
import sys

from search import improve
from seeded_search import search
from verify import normalized_area, read_points


def refine(parent, seed, budget):
    if normalized_area(parent) <= 0:
        raise ValueError("parent has a degenerate triangle")
    candidate = search(parent, seed, budget)
    return improve(candidate, finest_power=min(budget, 18))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, required=True)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    try:
        start = read_points(args.parent)
        candidate = refine(start, args.seed, args.budget)
        print(f"Exact area gain: {normalized_area(candidate) - normalized_area(start)}",
              file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid parent or refinement: {error}\n")
    for point in candidate:
        print(*point)
