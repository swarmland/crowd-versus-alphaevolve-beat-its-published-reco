"""Round signed peak moments and polish exact mass-preserving transfers."""

import argparse
from fractions import Fraction
from pathlib import Path
from random import Random
import sys

from compare import radix_score
from hybrid import quantize
from polish import exact_direction
from verify import convolve, integer_heights, score

from contact_moments import contact_signs
from rational_polish import polish

GRID_MASS = 10**39
GROUPS = 8


def rounded_repair(heights, samples, reference, rng, limit):
    size = len(heights)
    axis = exact_direction(heights, samples, rng, limit)
    groups = tuple(i * GROUPS // size for i in range(size))
    moments = []
    for index in sorted(range(len(samples)), key=lambda k: abs(samples[k]), reverse=True)[:8]:
        sign = 1 if samples[index] > 0 else -1
        derivative = [sign * heights[index-i] if 0 <= index-i < size else 0
                      for i in range(size)]
        total = sum(derivative)
        direction = [0] * GROUPS
        for i, move in enumerate(axis):
            direction[groups[i]] -= (size * derivative[i] - total) * move
        moments.append(direction)

    best, exact = heights, reference
    for signs in contact_signs(moments, rng, rounds=4):
        weights = [value * (16 + signs[group]) for value, group in zip(axis, groups, strict=True)]
        adjustment = sum(weights)
        moves = [size * value - adjustment for value in weights]
        extent = max(map(abs, moves))
        if not extent:
            continue
        direction = [limit * Fraction(value, extent) for value in moves]

        def shifted(step):
            return quantize(heights, [step * value for value in direction])

        refined = polish(lambda t: radix_score(shifted(t)) if t else reference,
                         0, 1, budget=8, levels=5, maximize=False)
        if refined.score < exact:
            trial = shifted(refined.step)
            if score(trial) == refined.score:
                best, exact = trial, refined.score
    return best, exact


def search(parent, seed, budget):
    initial = exact = score(parent)
    mass = sum(parent)
    scale = max(1, (GRID_MASS + abs(mass) - 1) // abs(mass))
    if mass < 0:
        scale = -scale
    heights = [scale * value for value in parent]
    rng = Random(seed)
    samples = convolve(heights)
    for _ in range(budget):
        limit = Fraction(1, 10**rng.randrange(11, 28))
        candidate, value = rounded_repair(heights, samples, exact, rng, limit)
        if value < exact:
            heights, exact = candidate, value
            samples = convolve(heights)
    return (heights, exact) if exact < initial else (parent, initial)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    try:
        parent = integer_heights([Fraction(row) for row in args.parent.read_text().splitlines()])
        if len(parent) != 150:
            raise ValueError("expected 150 heights")
        best, exact = search(parent, args.seed, args.budget)
        print(f"Exact SDP and rational polish peak reduction: {score(parent) - exact}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid witness or polished trial: {error}\n")
    print(*best, sep="\n")
