"""Certify the sum of radii for the 21-circle perimeter-four rectangle packing."""
import argparse
from fractions import Fraction
from itertools import combinations
from pathlib import Path


def check(circles):
    if len(circles) != 21 or any(len(row) != 3 for row in circles):
        raise ValueError("expected 21 triples")
    if any(r <= 0 for x, y, r in circles):
        raise ValueError("nonpositive radius")
    width = max(x+r for x, y, r in circles) - min(x-r for x, y, r in circles)
    height = max(y+r for x, y, r in circles) - min(y-r for x, y, r in circles)
    if width + height > 2:
        raise ValueError("bounding rectangle exceeds perimeter four")
    for (x, y, r), (a, b, s) in combinations(circles, 2):
        if (x-a)**2 + (y-b)**2 < (r+s)**2:
            raise ValueError("overlapping circles")
    score = sum(r for x, y, r in circles)
    if score < Fraction(2365, 1000):
        raise ValueError("sum falls below the published bound")
    return score


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path, nargs="?", default=Path(__file__).with_name("circles.txt"))
    try:
        rows = parser.parse_args().certificate.read_text().splitlines()
        score = check([tuple(map(Fraction, row.split())) for row in rows])
    except (ValueError, OSError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid certificate: {error}\n")
    print(f"21 circles; 210 disjoint pairs; sum of radii = {score} >= 2.365")
