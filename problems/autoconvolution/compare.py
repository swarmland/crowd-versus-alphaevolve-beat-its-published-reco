"""Compare two exact witnesses, verifying each via a signed radix expansion."""
import argparse
from fractions import Fraction
from math import lcm
from pathlib import Path

from verify import score

PUBLISHED_SCORE = Fraction(3715322969584991087200, 2529560809151404739283)
TARGET = Fraction(1462205, 1000000)


def radix_score(values):
    denominator = lcm(*(x.denominator for x in values))
    heights = [int(x * denominator) for x in values]
    mass = sum(heights)
    if not mass:
        raise ValueError("zero integral")
    # Every coefficient of H(x)^2 has magnitude <= ||h||_1^2.
    # This odd radix gives a unique centered remainder for either sign.
    limit = sum(map(abs, heights)) ** 2
    radix = 2 * limit + 1
    packed = 0
    for height in reversed(heights):
        packed = packed * radix + height
    remaining = packed * packed
    peak = 0
    for _ in range(2 * len(heights) - 1):
        remaining, digit = divmod(remaining + limit, radix)
        peak = max(peak, abs(digit - limit))
    if remaining:
        raise ArithmeticError("unexpected high coefficient")
    return Fraction(2 * len(heights) * peak, mass * mass)


def evaluate(path):
    values = [Fraction(line) for line in path.read_text().splitlines()]
    if len(values) != 150:
        raise ValueError("expected 150 heights")
    direct = score(values)
    if radix_score(values) != direct:
        raise ValueError("direct and radix scores disagree")
    return direct


def compare(baseline, candidate, target=TARGET):
    published = evaluate(baseline)
    if published != PUBLISHED_SCORE:
        raise ValueError("reference does not reproduce the published witness score")
    achieved = evaluate(candidate)
    if achieved >= published:
        raise ValueError("candidate must strictly improve the published witness")
    if target is not None and achieved >= target:
        raise ValueError("candidate must certify a bound below 1.462205")
    return published, achieved


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=folder / "heights.txt")
    parser.add_argument("--candidate", type=Path, default=folder / "improved-heights.txt")
    parser.add_argument("--any-improvement", action="store_true",
                        help="Require a strict gain without the 1.462205 target.")
    args = parser.parse_args()
    try:
        published, achieved = compare(args.baseline, args.candidate, None if args.any_improvement else TARGET)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid witness: {error}\n")
    print(f"published witness = {published}")
    print(f"candidate witness = {achieved}")
    if args.any_improvement:
        print("Both methods agree. Candidate strictly improves the published witness.")
    else:
        print("Both methods agree. Candidate certifies C3' < 1.462205.")
