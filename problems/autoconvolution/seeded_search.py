"""Search seeded mass transfers and certify quantized signed heights exactly."""
import argparse
from pathlib import Path
from random import Random
import sys

from compare import radix_score
from verify import convolve, score


def certify_transfer(heights, donor, recipient, proposal, reference):
    delta = round(proposal)
    if not delta:
        return heights, reference

    candidate = heights.copy()
    candidate[donor] -= delta
    candidate[recipient] += delta
    achieved = score(candidate)
    return (candidate, achieved) if achieved < reference else (heights, reference)


def search(heights, seed, budget):
    rng = Random(seed)
    reference = score(heights)
    mass = abs(sum(heights))
    coefficients = convolve(heights)
    for _ in range(budget):
        peak = max(range(len(coefficients)), key=lambda index: abs(coefficients[index]))
        sign = 1 if coefficients[peak] > 0 else -1
        donor, recipient = rng.sample(range(len(heights)), 2)
        gradients = [sign * heights[peak - index] if 0 <= peak - index < len(heights) else 0
                     for index in (donor, recipient)]
        if gradients[0] < gradients[1]:
            donor, recipient = recipient, donor

        proposal = mass * 10 ** rng.uniform(-14, -6)
        candidate, achieved = certify_transfer(heights, donor, recipient, proposal, reference)
        if achieved < reference:
            heights, reference = candidate, achieved
            coefficients = convolve(heights)
    return heights, reference


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    source = Path(__file__).with_name("improved-heights.txt")
    baseline = [int(row) for row in source.read_text().splitlines()]
    heights, achieved = search(baseline, args.seed, args.budget)
    if radix_score(heights) != achieved:
        parser.exit(1, "direct and radix scores disagree\n")
    print(f"Exact drop: {score(baseline) - achieved}", file=sys.stderr)
    print(*heights, sep="\n")
