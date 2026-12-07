"""Verify a 21-circle candidate and require a strict gain over the 2025 witness."""
import argparse
from fractions import Fraction
from pathlib import Path

from verify import check, read_circles

BASELINE_SCORE = Fraction(236583213341676313, 100000000000000000)


def check_candidate(path):
    score = check(read_circles(path))
    if score <= BASELINE_SCORE:
        raise ValueError(f"radius sum {score} does not improve on {BASELINE_SCORE}")
    return score


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    try:
        score = check_candidate(parser.parse_args().candidate)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid or non-improving candidate: {error}\n")
    print(f"certified radius sum = {score}")
