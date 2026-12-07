"""Form and optionally optimize an exact cell-average projection of Weill's witness."""

import argparse
from pathlib import Path
import sys

from finer_grid import packed_score, search
from verify_external_signed import CELL_COUNT, read_heights

POWERS = (16, 64, 256, 1024, 4096, 16384, 65536, 262144, 1048576)


def coarsen(heights, bins):
    if bins <= 0:
        raise ValueError("the target bin count must be positive")
    group, remainder = divmod(len(heights), bins)
    if not group or remainder:
        raise ValueError("the target bin count must divide the source bin count")
    # The sums differ from the cell averages by one common factor.
    return [sum(heights[i:i+group]) for i in range(0, len(heights), group)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--bins", type=int, required=True)
    parser.add_argument("--optimize", action="store_true")
    args = parser.parse_args()
    if args.bins < 1 or CELL_COUNT % args.bins:
        parser.error(f"--bins must be a positive divisor of {CELL_COUNT}")

    try:
        coarse = coarsen(read_heights(args.source), args.bins)
        result = search(coarse, 1, 3, 1, 500, fft=True, powers=POWERS) if args.optimize else coarse
        before, achieved = packed_score(coarse), packed_score(result)
    except (OSError, ValueError) as error:
        parser.exit(1, f"invalid source or candidate: {error}\n")
    print(f"Exact projected score = {before}", file=sys.stderr)
    print(f"Exact resulting score = {achieved}", file=sys.stderr)
    print(*result, sep="\n")


if __name__ == "__main__":
    main()
