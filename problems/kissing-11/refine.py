"""Refine an explicitly supplied exact kissing configuration."""
import argparse
from pathlib import Path

from check_candidate import read_vectors, validate_angles
from seeded_search import extend


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, required=True)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    points = read_vectors(args.parent)
    validate_angles(points)
    for point in extend(points, args.seed, args.budget):
        print(*point)
