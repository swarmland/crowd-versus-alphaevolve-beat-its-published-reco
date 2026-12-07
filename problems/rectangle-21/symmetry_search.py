"""Seed rectangle symmetries and refine covariance proposals with exact active bounds."""
import argparse
from pathlib import Path
from random import Random
import sys

from hybrid import perimeter_four_frame
from seeded_search import certify_move
from verify import check, read_circles

sys.path.append(str(Path(__file__).resolve().parents[2]))
from packing_cma import search_centers


def symmetric(circles, rng):
    sx, sy = rng.choice((-1, 1)), rng.choice((-1, 1))
    if rng.randrange(2):
        return [(sx*y, sy*x, r) for x, y, r in circles]
    return [(sx*x, sy*y, r) for x, y, r in circles]


def search(parent, seed, budget):
    rng = Random(seed)
    seeded = symmetric(parent, rng)
    ox, oy, _ = seeded[0]
    local = [(x-ox, y-oy, r) for x, y, r in seeded]
    refined = search_centers(local, rng, budget, perimeter_four_frame, certify_move)
    candidate = [(x+ox, y+oy, r) for x, y, r in refined]
    return candidate if check(candidate) > check(parent) else parent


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
        candidate = search(parent, args.seed, args.budget)
        print(f"Exact symmetry-search radius gain: {check(candidate)-reference}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid packing or active refinement: {error}\n")
    for row in candidate:
        print(*row)
