"""Destroy and repair rectangle disk clusters with exact-certified SQP."""
import argparse
from pathlib import Path
import sys

from hybrid import search
from verify import check, read_circles

from packing_repair import repair_packing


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
        candidate = repair_packing(parent, args.seed, args.budget, search, check)
        print(f"Exact repaired radius gain: {check(candidate) - check(parent)}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid parent or repair: {error}\n")
    for circle in candidate:
        print(*circle)
