"""Search the unit-square packing with MILP ray choices and contact homotopy."""

import argparse
from pathlib import Path
import sys

from seeded_search import certify_move
from verify import check, read_circles

sys.path.append(str(Path(__file__).resolve().parents[2]))
from packing_milp import search as packing_search


def search(parent, seed, budget):
    before = check(parent)
    result = packing_search(parent, seed, budget, frames=lambda *_: ((0, 1, 0, 1),),
                            certify_move=certify_move)
    return result if check(result) > before else parent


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
        best = search(parent, args.seed, args.budget)
        print(f"Exact MILP and homotopy radius gain: {check(best) - check(parent)}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid packing or contact refinement: {error}\n")
    for row in best:
        print(*row)
