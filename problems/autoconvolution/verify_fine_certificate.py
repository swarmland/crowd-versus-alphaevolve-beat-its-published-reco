"""Standalone exact checker for the refined signed C3 upper bounds."""

import argparse
from fractions import Fraction
from hashlib import sha256
from math import lcm
from pathlib import Path

PAPER_UPPER_BOUND = Fraction("1.4688")
COMPANION_UPPER_BOUND = Fraction(3715322969584991087200, 2529560809151404739283)


def check(path, bin_count):
    raw = path.read_bytes()
    heights = [Fraction(line) for line in raw.decode("ascii").splitlines()]
    if len(heights) != bin_count:
        raise ValueError(f"expected {bin_count} step heights")

    denominator = lcm(*(height.denominator for height in heights))
    rows = [height.numerator * (denominator // height.denominator) for height in heights]
    total = sum(rows)
    if not total:
        raise ValueError("the step function has zero integral")

    peak = 0
    peak_index = 0
    for k in range(2 * bin_count - 1):
        left = max(0, k - bin_count + 1)
        right = min(k, bin_count - 1)
        coefficient = 0
        while left < right:
            coefficient += 2 * rows[left] * rows[right]
            left += 1
            right -= 1
        if left == right:
            coefficient += rows[left] ** 2
        if abs(coefficient) > peak:
            peak, peak_index = abs(coefficient), k

    return Fraction(2 * bin_count * peak, total**2), peak_index, sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path)
    parser.add_argument("--bins", type=int, choices=(1200, 2400, 4800, 9600), default=1200)
    parser.add_argument("--companion", type=Path, help="Also recertify the 150-bin AlphaEvolve witness.")
    args = parser.parse_args()
    try:
        candidate, knot, digest = check(args.certificate, args.bins)
        margin = PAPER_UPPER_BOUND - candidate
        if margin <= 0:
            raise ValueError("the candidate does not improve the published 1.4688 bound")
        if args.companion:
            companion, _, companion_digest = check(args.companion, 150)
            if companion != COMPANION_UPPER_BOUND:
                raise ValueError("the companion does not reproduce the exact AlphaEvolve reference")
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"verification failed: {error}\n")

    print(f"Certificate SHA-256 = {digest}")
    print(f"Checked {args.bins} signed heights and {2 * args.bins - 1} knot coefficients. "
          f"Peak coefficient index = {knot}.")
    print(f"Exact upper bound for C3 = {candidate}")
    print("AlphaEvolve's published upper bound for C3 = 1.4688")
    print(f"Exact margin below 1.4688 = {margin}")
    if args.companion:
        print(f"AlphaEvolve companion SHA-256 = {companion_digest}")
        print(f"Exact AlphaEvolve companion upper bound = {companion}")
        print(f"Exact margin below the companion upper bound = {companion - candidate}")


if __name__ == "__main__":
    main()
