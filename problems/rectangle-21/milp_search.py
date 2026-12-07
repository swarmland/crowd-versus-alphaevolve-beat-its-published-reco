"""Choose rectangle aspects and disk rays by MILP, then correct contacts."""

import argparse
from pathlib import Path
import sys

from hybrid import perimeter_four_frame
from seeded_search import certify_move
from verify import check, read_circles

sys.path.append(str(Path(__file__).resolve().parents[2]))
from packing_milp import search as packing_search


def candidate_frames(disks, fixed, limit):
    base = perimeter_four_frame(disks)
    left, right, bottom, _ = base
    width = right - left
    min_x, max_x = min(x-r for x, _, r in fixed), max(x+r for x, _, r in fixed)
    min_y, max_y = min(y-r for _, y, r in fixed), max(y+r for _, y, r in fixed)
    min_width, max_width = max_x - min_x, 2 - (max_y - min_y)
    yield base
    for candidate_width in (max(min_width, width - limit), min(max_width, width + limit)):
        if candidate_width == width:
            continue
        height = 2 - candidate_width
        x = min(min_x, max(max_x - candidate_width, left))
        y = min(min_y, max(max_y - height, bottom))
        yield x, x + candidate_width, y, y + height


def search(parent, seed, budget):
    before = check(parent)
    result = packing_search(parent, seed, budget, frames=candidate_frames,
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
