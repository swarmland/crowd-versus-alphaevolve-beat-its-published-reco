"""Search for larger rational radii at the published disk centers."""
import argparse
from fractions import Fraction
from pathlib import Path
import sys

from verify import check, contained, disjoint, read_circles


def grow(circles, finest_power):
    result = list(circles)
    for power in range(1, finest_power + 1):
        increment = Fraction(1, 10**power)
        for index, (x, y, radius) in enumerate(result):
            trial = x, y, radius + increment
            if contained(trial) and all(
                disjoint(trial, other)
                for other_index, other in enumerate(result)
                if other_index != index
            ):
                result[index] = trial
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--finest-power", type=int, default=18)
    args = parser.parse_args()
    if args.finest_power < 0:
        parser.error("--finest-power must be nonnegative")
    baseline = read_circles(Path(__file__).with_name("circles.txt"))
    reference = check(baseline)
    candidate = grow(baseline, args.finest_power)
    score = check(candidate)
    for circle in candidate:
        print(*circle)
    print(f"Exact radius gain over historical witness: {score - reference}", file=sys.stderr)
