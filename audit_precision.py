"""Independently audit the five pinned historical constructions."""
import subprocess
import sys
from decimal import Decimal
from fractions import Fraction
from itertools import combinations, permutations
from math import lcm
from pathlib import Path

PROBLEMS = Path(__file__).resolve().parent / "problems"


def integer_rows(path, count, width):
    rows = [[Fraction(Decimal(token)) for token in line.split()]
            for line in path.read_text().splitlines()]
    if len(rows) != count or any(len(row) != width for row in rows):
        raise ValueError(f"{path.name}: expected {count} rows of {width} values")
    scale = lcm(*(v.denominator for row in rows for v in row))
    return [tuple(int(v * scale) for v in row) for row in rows], scale


def circle_score(path, count, unit_square):
    circles, scale = integer_rows(path, count, 3)
    if any(r <= 0 for x, y, r in circles):
        raise ValueError("invalid disk radius")
    spans = []
    for axis in (0, 1):
        low = min(row[axis] - row[2] for row in circles)
        high = max(row[axis] + row[2] for row in circles)
        if unit_square and (low < 0 or high > scale):
            raise ValueError("disk outside unit square")
        spans.append(high - low)
    if not unit_square and sum(spans) > 2 * scale:
        raise ValueError("rectangle perimeter exceeds four")
    for (x, y, r), (a, b, s) in combinations(circles, 2):
        if (x-a)**2 + (y-b)**2 < (r+s)**2:
            raise ValueError("disk interiors overlap")
    return Fraction(sum(r for x, y, r in circles), scale)


def doubled_area(a, b, c):
    x, y = a
    u, v = b
    s, t = c
    return x*(v-t) + u*(t-y) + s*(y-v)


def triangle_score(path):
    points, _ = integer_rows(path, 13, 2)
    minimum = min(abs(doubled_area(*triple)) for triple in combinations(points, 3))
    if minimum == 0:
        raise ValueError("degenerate triangle")
    # With no collinear triple, every supporting oriented edge occurs once.
    hull = sum(x*v - y*u for (x,y), (u,v) in permutations(points, 2)
               if all(doubled_area((x,y), (u,v), p) >= 0 for p in points))
    return Fraction(minimum, hull)


def convolution_score(path):
    rows, _ = integer_rows(path, 150, 1)
    heights = [h for h, in rows]
    n = len(heights)
    coefficients = [sum(heights[j] * heights[k-j]
                        for j in range(max(0, k-n+1), min(n, k+1)))
                    for k in range(2*n-1)]
    return Fraction(2*n*max(map(abs, coefficients)), sum(heights)**2)


def check(name, actual, expected):
    if actual != expected:
        raise ValueError(f"{name}: got {actual}, expected historical score {expected}")
    print(f"{name} = {actual}", flush=True)


def main():
    # The dimension and count checks and the normalized inner-product
    # inequality live in the Decimal audit alongside the sphere certificate.
    subprocess.run([sys.executable, "-B", str(PROBLEMS / "kissing-11/audit.py")], check=True)
    for problem, count, square, expected in (
        ("square-26", 26, True, "2.63586275641369812"),
        ("rectangle-21", 21, False, "2.36583213341676313"),
    ):
        score = circle_score(PROBLEMS / problem / "circles.txt", count, square)
        check(problem, score, Fraction(expected))
    check("heilbronn-13", triangle_score(PROBLEMS / "heilbronn-13/points.txt"),
          Fraction(504422057374594636888420448453, 16304873344104718091327257943260))
    check("autoconvolution", convolution_score(PROBLEMS / "autoconvolution/heights.txt"),
          Fraction(3715322969584991087200, 2529560809151404739283))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, ArithmeticError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"precision audit failed: {error}")
