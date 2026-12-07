"""Independently reproduce Weill's pinned 102,400-cell signed witness."""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
from math import lcm
from pathlib import Path

from verify_fine_certificate import PAPER_UPPER_BOUND, byte_coefficients

CELL_COUNT = 102_400
EXPECTED_SHA = "391cc726acbab3a7f4216dedab2ec5dd74cb797dc12189966dac11a0dee31e2d"
EXPECTED_KNOT = 30_289
EXPECTED_SCORE = Fraction(
    513655524515252183593642627316297728000, 353926313748615382700541734286037793169)
MAX_FINITE = Fraction((1 << 53) - 1) * (1 << 971)


def power_two(exponent):
    return Fraction(1 << exponent) if exponent >= 0 else Fraction(1, 1 << -exponent)


def binary64(value):
    """Round an exact rational to binary64 with round-to-nearest, ties-to-even."""
    if not value:
        return Fraction(0)
    magnitude = abs(value)
    exponent = magnitude.numerator.bit_length() - magnitude.denominator.bit_length()
    if magnitude < power_two(exponent):
        exponent -= 1
    spacing = power_two(max(-1074, exponent - 52))
    rounded = round(value / spacing) * spacing
    if abs(rounded) > MAX_FINITE:
        raise ValueError("height overflows finite binary64")
    return rounded


def read_heights(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED_SHA:
        raise ValueError("certificate digest does not match the pinned source")
    decoded = json.loads(raw, parse_float=Fraction, parse_int=Fraction)
    values = decoded["values"]
    if len(values) != CELL_COUNT:
        raise ValueError(f"expected {CELL_COUNT} signed heights")
    exact = [binary64(value) for value in values]
    denominator = lcm(*(value.denominator for value in exact))
    heights = [value.numerator * (denominator // value.denominator) for value in exact]
    return heights


def verify(path):
    heights = read_heights(path)
    mass = sum(heights)
    if not mass:
        raise ValueError("the step function has zero integral")
    knot, peak = max(enumerate(byte_coefficients(heights)), key=lambda item: abs(item[1]))
    lower = max(0, knot - CELL_COUNT + 1)
    upper = min(knot, CELL_COUNT - 1)
    direct = sum(heights[j] * heights[knot-j] for j in range(lower, upper + 1))
    score = Fraction(2 * CELL_COUNT * abs(peak), mass**2)
    if (score, knot, peak) != (EXPECTED_SCORE, EXPECTED_KNOT, direct):
        raise ValueError("exact peak or score disagrees with the pinned result")
    return score


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path)
    args = parser.parse_args()
    try:
        score = verify(args.certificate)
    except (KeyError, OSError, TypeError, ValueError) as error:
        parser.exit(1, f"verification failed: {error}\n")
    print(f"Weill witness: {CELL_COUNT} exact binary64 heights, {2*CELL_COUNT-1} integer knots.")
    print(f"Exact C3 upper bound = {score}")
    print(f"Exact margin to AlphaEvolve's published 1.4688 = {PAPER_UPPER_BOUND-score}")


if __name__ == "__main__":
    main()
