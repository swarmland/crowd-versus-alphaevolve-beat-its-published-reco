"""Round disk and aspect moments and polish exact rectangle steps."""

import argparse
from pathlib import Path
import sys

from milp_search import candidate_frames
from seeded_search import certify_move
from verify import check, read_circles

sys.path.append(str(Path(__file__).resolve().parents[2]))
from packing_sdp import search as packing_search


def search(parent, seed, budget):
    exact = check(parent)
    best = packing_search(parent, seed, budget, frames=candidate_frames,
                          certify_move=certify_move)
    return best if check(best) > exact else parent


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
        print(f"Exact SDP and rational polish radius gain: {check(best) - check(parent)}",
              file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid packing or polished step: {error}\n")
    for disk in best:
        print(*disk)
