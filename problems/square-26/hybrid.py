"""Refine square disks with a clearance-gradient LP and exact acceptance."""
import argparse
from pathlib import Path
from random import Random
import sys

from seeded_search import certify_move
from verify import check, read_circles

sys.path.append(str(Path(__file__).resolve().parents[2]))
from packing_lp import propose_disk

SCALE = 10**15


def search(parent, seed, budget, *, curvature=0.0, focus=None):
    rng = Random(seed)
    result = list(parent)
    for _ in range(budget):
        index = rng.randrange(len(result)) if focus is None else rng.choice(focus)
        current = result[index]
        others = result[:index] + result[index + 1:]
        center = tuple(map(float, current[:2]))
        neighbors = [tuple(map(float, disk)) for disk in others]
        limit = 10 ** rng.uniform(-10, -4)
        proposal = propose_disk(center, neighbors, (0, 1, 0, 1), rng, limit,
                                2 / SCALE, curvature=curvature)
        result[index] = certify_move(proposal, current, others, scale=SCALE)
    return result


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
        print(f"Exact radius gain: {check(result) - reference}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid parent or refinement: {error}\n")
    for circle in result:
        print(*circle)
