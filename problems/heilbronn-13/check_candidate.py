"""Require a 13-point Heilbronn configuration to beat the exact 2025 score."""
import argparse
from fractions import Fraction
from pathlib import Path

from verify import normalized_area, read_points

BASELINE_SCORE = Fraction(504422057374594636888420448453, 16304873344104718091327257943260)


def check_candidate(path):
    score = normalized_area(read_points(path))
    if score <= BASELINE_SCORE:
        raise ValueError(f"normalized area {score} does not improve on {BASELINE_SCORE}")
    return score


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    try:
        score = check_candidate(parser.parse_args().candidate)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid or non-improving candidate: {error}\n")
    print(f"certified normalized area = {score}")
