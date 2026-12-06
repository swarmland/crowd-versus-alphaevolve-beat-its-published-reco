"""Verify the B.11 distance criterion using arbitrary-precision integers."""
import argparse
from itertools import combinations
from pathlib import Path


def read_points(path):
    points = [tuple(map(int, line.split())) for line in path.read_text().splitlines()]
    if len(points) != 593 or any(len(p) != 11 for p in points):
        raise ValueError("expected 593 rows of 11 integers")
    if any(not any(p) for p in points):
        raise ValueError("the zero vector cannot be normalized")
    return points


def distance_bounds(points):
    radius = max(sum(x*x for x in p) for p in points)
    distance = min(sum((x-y)**2 for x, y in zip(p, q)) for p, q in combinations(points, 2))
    if distance < radius:
        raise ValueError("minimum squared distance is below maximum squared norm")
    return radius, distance


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", nargs="?", type=Path, default=Path(__file__).with_name("centers.txt"))
    try:
        points = read_points(parser.parse_args().certificate)
        radius, distance = distance_bounds(points)
    except (ValueError, OSError) as error:
        parser.exit(1, f"invalid certificate: {error}\n")
    print(f"maximum squared norm = {radius}\nminimum squared distance = {distance}")
    print(f"pairs checked = {len(points)*(len(points)-1)//2}\nK(11) >= {len(points)}")
