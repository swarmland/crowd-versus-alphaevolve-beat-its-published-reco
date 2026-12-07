"""Require a strict improvement over the 593-direction kissing certificate."""
import argparse
from itertools import combinations
from pathlib import Path


def read_vectors(path, dimension=11):
    points = [tuple(map(int, line.split())) for line in path.read_text().splitlines()]
    if not points or any(len(point) != dimension for point in points):
        raise ValueError(f"expected nonempty rows of {dimension} integer coordinates")
    if any(not any(point) for point in points):
        raise ValueError("zero vector cannot be normalized")
    return points


def squared_norm(point):
    return sum(x * x for x in point)


def compatible(left, left_norm, right, right_norm):
    dot = sum(x * y for x, y in zip(left, right))
    return dot <= 0 or 4 * dot * dot <= left_norm * right_norm


def validate_angles(points):
    norms = [squared_norm(point) for point in points]
    for (i, left), (j, right) in combinations(enumerate(points), 2):
        if not compatible(left, norms[i], right, norms[j]):
            raise ValueError(f"angle below 60 degrees at rows {i + 1} and {j + 1}")


def certified_count(path):
    points = read_vectors(path)
    validate_angles(points)
    return len(points)


def check_candidate(path, baseline=593):
    count = certified_count(path)
    if count <= baseline:
        raise ValueError(f"{count} directions do not improve on {baseline}")
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--score-only", action="store_true",
                        help="Check all angles and report the count even without a gain.")
    args = parser.parse_args()
    try:
        evaluator = certified_count if args.score_only else check_candidate
        count = evaluator(args.candidate)
    except (OSError, ValueError) as error:
        parser.exit(1, f"invalid or non-improving candidate: {error}\n")
    print(f"K(11) >= {count}")
