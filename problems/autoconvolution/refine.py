"""Refine a parent signed witness with seeded and exact transfers."""
import argparse
from fractions import Fraction
from pathlib import Path
import sys

from compare import radix_score
from search import exact_transfer_search
from seeded_search import search
from verify import integer_heights, score


def refine(values, seed, budget):
    if len(values) != 150:
        raise ValueError("expected 150 heights")
    heights = integer_heights(values)
    candidate, _ = search(heights, seed, budget)
    polished = exact_transfer_search(candidate, min(budget, 24))
    if score(polished) != radix_score(polished):
        raise ValueError("direct and radix scores disagree")
    return polished


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, required=True)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    try:
        parent = [Fraction(row) for row in args.parent.read_text().splitlines()]
        candidate = refine(parent, args.seed, args.budget)
        print(f"Exact normalized peak reduction: {score(parent) - score(candidate)}",
              file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid parent or refinement: {error}\n")
    print(*candidate, sep="\n")
