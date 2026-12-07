"""Evaluate the signed step-function witness for C3 prime."""
import argparse
from fractions import Fraction
from math import lcm
from pathlib import Path


def integer_heights(values):
    scale = lcm(*(height.denominator for height in values))
    return [int(height * scale) for height in values]


def convolve(heights):
    coefficients = [0] * (2*len(heights)-1)
    for i, left in enumerate(heights):
        for j, right in enumerate(heights):
            coefficients[i+j] += left * right
    return coefficients


def score(heights):
    mass = sum(heights)
    if not mass:
        raise ValueError("zero integral")
    return Fraction(2 * len(heights) * max(map(abs, convolve(heights))), mass**2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path, nargs="?", default=Path(__file__).with_name("heights.txt"))
    try:
        heights = [Fraction(line) for line in parser.parse_args().certificate.read_text().splitlines()]
        if len(heights) != 150:
            raise ValueError("expected 150 step heights")
        bound = score(heights)
        if bound > Fraction(14688, 10000):
            raise ValueError("witness exceeds published upper bound")
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid certificate: {error}\n")
    print(f"150 heights; 299 convolution coefficients; C3' <= {bound} <= 1.4688")
