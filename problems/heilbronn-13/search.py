"""Search rational coordinate moves for the 13-point Heilbronn witness."""
import argparse
from fractions import Fraction
from math import lcm
from pathlib import Path
import sys

from verify import normalized_area, read_points


def improve(points, finest_power):
    scale = lcm(10**finest_power, *(value.denominator for point in points for value in point))
    grid = [(int(x * scale), int(y * scale)) for x, y in points]
    score = normalized_area(grid)
    for power in range(1, finest_power + 1):
        step = scale // 10**power
        for index in range(len(grid)):
            x, y = grid[index]
            best = grid[index]
            for move in ((x + step, y), (x - step, y), (x, y + step), (x, y - step)):
                grid[index] = move
                try:
                    candidate = normalized_area(grid)
                except ValueError:
                    continue
                if candidate > score:
                    score = candidate
                    best = move
            grid[index] = best
    return [(Fraction(x, scale), Fraction(y, scale)) for x, y in grid]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--finest-power", type=int, default=18)
    args = parser.parse_args()
    if args.finest_power < 0:
        parser.error("--finest-power must be nonnegative")
    baseline = read_points(Path(__file__).with_name("points.txt"))
    candidate = improve(baseline, args.finest_power)
    for point in candidate:
        print(*point)
    print(
        f"Exact normalized area gain over historical witness: "
        f"{normalized_area(candidate) - normalized_area(baseline)}",
        file=sys.stderr,
    )
