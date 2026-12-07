"""Map unit-square disk contact neighborhoods and polish pair clearances."""

import argparse
from pathlib import Path
import sys

from verify import check, read_circles

sys.path.append(str(Path(__file__).resolve().parents[2]))
from packing_map import search as packing_search


def search(parent, seed, budget):
    return packing_search(parent, seed, budget, frame=lambda _: (0, 1, 0, 1),
                          check=check, features=lambda _: ())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    try:
        parent = read_circles(args.parent)
        reference = check(parent)
        result = search(parent, args.seed, args.budget)
        print(f"Exact MAP-Elites radius gain: {check(result) - reference}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid packing or contact refinement: {error}\n")
    for row in result:
        print(*row)
