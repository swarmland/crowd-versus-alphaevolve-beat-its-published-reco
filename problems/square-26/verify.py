"""Certify the sum of radii for the 26-circle unit square packing."""
import argparse
from fractions import Fraction
from itertools import combinations
from pathlib import Path


def read_circles(path):
    return [tuple(map(Fraction, row.split())) for row in path.read_text().splitlines()]


def contained(circle):
    x, y, r = circle
    return 0 < r <= min(x, y, 1-x, 1-y)


def disjoint(left, right):
    x, y, r = left
    a, b, s = right
    return (x-a)**2 + (y-b)**2 >= (r+s)**2


def check(circles):
    if len(circles) != 26 or any(len(row) != 3 for row in circles):
        raise ValueError("expected 26 triples")
    if any(not contained(circle) for circle in circles):
        raise ValueError("nonpositive radius or circle outside square")
    for left, right in combinations(circles, 2):
        if not disjoint(left, right):
            raise ValueError("overlapping circles")
    score = sum(r for x, y, r in circles)
    if score < Fraction(2635, 1000):
        raise ValueError("sum falls below the published bound")
    return score


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path, nargs="?", default=Path(__file__).with_name("circles.txt"))
    try:
        score = check(read_circles(parser.parse_args().certificate))
    except (ValueError, OSError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid certificate: {error}\n")
    print(f"26 circles; 325 disjoint pairs; sum of radii = {score} >= 2.635")
