"""Certify the normalized minimum triangle area of a 13-point configuration."""
import argparse
from fractions import Fraction
from itertools import combinations
from pathlib import Path


def read_points(path):
    return [tuple(map(Fraction, row.split())) for row in path.read_text().splitlines()]


def determinant(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def lower_chain(points):
    chain = []
    for point in points:
        while len(chain) >= 2 and determinant(chain[-2], chain[-1], point) <= 0:
            chain.pop()
        chain.append(point)
    return chain[:-1]


def normalized_area(points):
    ordered = sorted(set(points))
    if len(points) != 13 or len(ordered) != 13 or any(len(p) != 2 for p in points):
        raise ValueError("expected 13 distinct planar points")
    hull = lower_chain(ordered) + lower_chain(reversed(ordered))
    twice_hull_area = sum(determinant((0, 0), a, b) for a, b in zip(hull, hull[1:] + hull[:1]))
    if twice_hull_area <= 0:
        raise ValueError("collinear configuration")
    least_area = min(abs(determinant(*triple)) for triple in combinations(points, 3))
    return Fraction(least_area, twice_hull_area)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", nargs="?", type=Path, default=Path(__file__).with_name("points.txt"))
    try:
        score = normalized_area(read_points(parser.parse_args().certificate))
        if score < Fraction(309, 10000):
            raise ValueError("minimum triangle is below the published baseline")
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid certificate: {error}\n")
    print(f"286 triangles; normalized minimum area = {score} >= 0.0309")
