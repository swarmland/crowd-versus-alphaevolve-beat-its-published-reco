"""Run batched exact tangency repairs for disks in the unit square."""

import argparse
from fractions import Fraction
from pathlib import Path
import sys

from verify import check, read_circles

sys.path.append(str(Path(__file__).resolve().parents[2]))
from contact_packing_search import run

FRAME = (Fraction(0), Fraction(1), Fraction(0), Fraction(1))


def search(parent, seed, budget, *, vectorized=False):
    return run(parent, seed, budget, frames=lambda *_: (FRAME,), check=check,
               vectorized=vectorized)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    parser.add_argument("--vectorized", action="store_true")
    args = parser.parse_args()
    try:
        parent = read_circles(args.parent)
        result = search(parent, args.seed, args.budget, vectorized=args.vectorized)
    except (ImportError, OSError, ValueError) as error:
        parser.exit(1, f"invalid packing or proposal setup: {error}\n")
    print(f"{result.proposals} proposals, {result.shortlisted} checked, {result.accepted} "
          f"accepted. Exact radius gain: {result.score-check(parent)}", file=sys.stderr)
    for row in result.witness:
        print(*row)


if __name__ == "__main__":
    main()
