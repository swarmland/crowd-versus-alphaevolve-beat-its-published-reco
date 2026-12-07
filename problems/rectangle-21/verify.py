"""Certify the sum of radii for the 21-circle perimeter-four rectangle packing."""
import argparse
from fractions import Fraction
from itertools import combinations
from pathlib import Path


def read_circles(path):
    return [tuple(map(Fraction, row.split())) for row in path.read_text().splitlines()]


def semiperimeter(circles):
    width = max(x+r for x, y, r in circles) - min(x-r for x, y, r in circles)
    height = max(y+r for x, y, r in circles) - min(y-r for x, y, r in circles)
    return width + height


def disjoint(left, right):
    x, y, r = left
    a, b, s = right
    return (x-a)**2 + (y-b)**2 >= (r+s)**2


def check(circles):
    if len(circles) != 21 or any(len(row) != 3 for row in circles):
        raise ValueError("expected 21 triples")
    if any(r <= 0 for x, y, r in circles):
        raise ValueError("nonpositive radius")
    if semiperimeter(circles) > 2:
        raise ValueError("bounding rectangle exceeds perimeter four")
    for left, right in combinations(circles, 2):
        if not disjoint(left, right):
            raise ValueError("overlapping circles")
    score = sum(r for x, y, r in circles)
    if score < Fraction(2365, 1000):
        raise ValueError("sum falls below the published bound")
    return score


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path, nargs="?", default=Path(__file__).with_name("circles.txt"))
    try:
        score = check(read_circles(parser.parse_args().certificate))
    except (ValueError, OSError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid certificate: {error}\n")
    print(f"21 circles; 210 disjoint pairs; sum of radii = {score} >= 2.365")
