"""Polish a perimeter-four packing basin with high-precision KKT clearance steps."""
import argparse
from pathlib import Path
import sys

from hybrid import perimeter_four_frame
from seeded_search import certify_move
from verify import check, read_circles

sys.path.append(str(Path(__file__).resolve().parents[2]))
from packing_kkt import polish


def search(parent, seed, budget, hop=False):
    offset_x, offset_y, _ = parent[0]
    local = [(x-offset_x, y-offset_y, radius) for x, y, radius in parent]
    result = polish(local, seed, budget, perimeter_four_frame, certify_move, hop)
    return [(x+offset_x, y+offset_y, radius) for x, y, radius in result]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=16)
    parser.add_argument("--hop", action="store_true")
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    try:
        parent = read_circles(args.parent)
        reference = check(parent)
        candidate = search(parent, args.seed, args.budget, args.hop)
        print(f"Exact polished radius difference: {check(candidate)-reference}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid packing or KKT proposal: {error}\n")
    for row in candidate:
        print(*row)
