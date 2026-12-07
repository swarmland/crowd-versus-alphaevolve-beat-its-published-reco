"""Run the fixed-grid cluster continuation for the disk packing benchmark."""

import argparse
from pathlib import Path
import sys

from milp_search import candidate_frames
from verify import check, read_circles

sys.path.append(str(Path(__file__).resolve().parents[2]))
from packing_levels import search as disk_search


def search(parent, seed, budget):
    return disk_search(parent, seed, budget, frames=candidate_frames, check=check)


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
        candidate = search(parent, args.seed, args.budget)
        print(f"Exact multi-resolution radius gain: {check(candidate) - check(parent)}",
              file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid packing or resolution: {error}\n")
    for disk in candidate:
        print(*disk)
