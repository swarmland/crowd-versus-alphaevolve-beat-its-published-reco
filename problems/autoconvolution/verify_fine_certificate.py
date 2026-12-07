"""Standalone exact checker for the refined signed C3 upper bounds."""

import argparse
from fractions import Fraction
from hashlib import sha256
from math import lcm
from pathlib import Path

PAPER_UPPER_BOUND = Fraction("1.4688")
COMPANION_UPPER_BOUND = Fraction(3715322969584991087200, 2529560809151404739283)


def direct_coefficients(rows):
    count = len(rows)
    for k in range(2 * count - 1):
        left = max(0, k - count + 1)
        right = min(k, count - 1)
        coefficient = 0
        while left < right:
            coefficient += 2 * rows[left] * rows[right]
            left += 1
            right -= 1
        if left == right:
            coefficient += rows[left] ** 2
        yield coefficient


def byte_coefficients(heights):
    """Yield exact signed coefficients from a byte-aligned integer square."""
    if not heights:
        raise ValueError("expected a nonempty step function")
    bound = sum(map(abs, heights))**2
    width = max(1, ((2 * bound).bit_length() + 7) // 8)
    radix = 1 << (8 * width)
    midpoint = radix // 2
    positive = b"".join(max(value, 0).to_bytes(width, "little") for value in heights)
    negative = b"".join(max(-value, 0).to_bytes(width, "little") for value in heights)
    packed = int.from_bytes(positive, "little") - int.from_bytes(negative, "little")
    digits = memoryview((packed * packed).to_bytes((2 * len(heights) - 1) * width, "little"))
    # Undo the borrow from the preceding coefficient before centering this digit.
    carry = 0
    for offset in range(0, len(digits), width):
        value = int.from_bytes(digits[offset:offset+width], "little") - carry
        if value >= midpoint:
            carry = -1
            yield value - radix
        else:
            carry = 0
            yield value
    if carry:
        raise ArithmeticError("unexpected terminal carry")


def check(path, bin_count, *, packed=False):
    raw = path.read_bytes()
    heights = [Fraction(line) for line in raw.decode("ascii").splitlines()]
    if len(heights) != bin_count:
        raise ValueError(f"expected {bin_count} step heights")

    denominator = lcm(*(height.denominator for height in heights))
    rows = [height.numerator * (denominator // height.denominator) for height in heights]
    total = sum(rows)
    if not total:
        raise ValueError("the step function has zero integral")

    coefficients = byte_coefficients if packed else direct_coefficients
    knot, peak = max(enumerate(coefficients(rows)), key=lambda item: abs(item[1]))
    return Fraction(2 * bin_count * abs(peak), total**2), knot, sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path)
    parser.add_argument("--bins", type=int, default=1200)
    parser.add_argument("--packed", action="store_true", help="Use byte-packed exact integer convolution.")
    parser.add_argument("--companion", type=Path, help="Also recertify the 150-bin AlphaEvolve witness.")
    args = parser.parse_args()
    if args.bins <= 0:
        parser.error("--bins must be positive")
    try:
        candidate, knot, digest = check(args.certificate, args.bins, packed=args.packed)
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
