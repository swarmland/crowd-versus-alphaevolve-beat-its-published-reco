"""Construct and certify low-degree signed peak-intersection repairs."""

import argparse
from fractions import Fraction
from functools import cache
from itertools import combinations
from pathlib import Path
import sys

from compare import radix_score
from verify import convolve, integer_heights, score

sys.path.append(str(Path(__file__).resolve().parents[2]))
from contact_elimination import inspect_contacts
from neighborhood_search import search_batches

MASS_GRID = 10**44
SCALES = (10, 14, 19, 24, 29, 34, 39)


def pair_product(left, right, index):
    lower = max(0, index - len(left) + 1)
    upper = min(index, len(left) - 1)
    return sum(left[j] * right[index - j] for j in range(lower, upper + 1))


def peak_polynomial(heights, first, second, index, sign):
    return {
        (0, 0): sign * pair_product(heights, heights, index),
        (1, 0): 2 * sign * pair_product(heights, first, index),
        (0, 1): 2 * sign * pair_product(heights, second, index),
        (2, 0): sign * pair_product(first, first, index),
        (1, 1): 2 * sign * pair_product(first, second, index),
        (0, 2): sign * pair_product(second, second, index),
    }


def intersections(heights, first, second, indices):
    models = [
        peak_polynomial(heights, first, second, index, sign) for index, sign in indices
    ]
    equalities = tuple(
        {key: a[key] - b[key] for key in a} for a, b in zip(models, models[1:])
    )
    analysis = inspect_contacts(equalities, 2, -1, 1, bits=48)
    for root in analysis.roots:
        u, v = tuple((lo + hi) / 2 for lo, hi in root.coordinates)
        if abs(u) <= 1 and abs(v) <= 1:
            yield u, v


def balanced_direction(length, rng, step):
    center = rng.randrange(2, length - 2)
    first = [0] * length
    sign = rng.choice((-1, 1))
    values = (sign * step, -2 * sign * step, sign * step)
    first[center - 1 : center + 2] = values
    return tuple(first)


def apply(heights, first, second, u, v):
    trial = [
        h + round(u * a + v * b) for h, a, b in zip(heights, first, second, strict=True)
    ]
    trial[-1] += sum(heights) - sum(trial)
    return tuple(trial)


def search(parent, seed, budget):
    if sum(parent) <= 0:
        raise ValueError("expected strictly positive signed mass")
    factor = max(1, (MASS_GRID + sum(parent) - 1) // sum(parent))
    initial = tuple(factor * h for h in parent)

    @cache
    def profile(heights):
        return tuple(convolve(heights))

    def propose(heights, rng):
        traces = profile(heights)
        active = sorted(range(len(traces)), key=lambda i: abs(traces[i]), reverse=True)[
            :4
        ]
        step = max(1, sum(heights) // 10 ** rng.choice(SCALES))
        directions = tuple(
            balanced_direction(len(heights), rng, step) for _ in range(2)
        )
        first, second = directions
        ranked = [(i, 1 if traces[i] > 0 else -1) for i in active]
        trials = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        if rng.randrange(4) == 0:
            for indices in list(combinations(ranked, 3))[:2]:
                trials.extend(intersections(heights, first, second, indices))
        candidates = [apply(heights, first, second, u, v) for u, v in trials]
        return min(candidates, key=lambda h: max(map(abs, profile(h))))

    def certify(heights):
        if sum(heights) <= 0:
            return None
        direct = score(heights)
        return direct if radix_score(heights) == direct else None

    def priority(rows):
        return [-Fraction(max(map(abs, profile(row))), sum(row) ** 2) for row in rows]

    result = search_batches(
        initial,
        seed=seed,
        budget=budget,
        batch_size=4,
        shortlist=3,
        propose=propose,
        estimate=priority,
        certify=certify,
        maximize=False,
    )
    return result if result.accepted else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    try:
        parent = integer_heights(
            [Fraction(line) for line in args.parent.read_text().splitlines()]
        )
        if len(parent) != 150:
            raise ValueError("expected 150 heights for the fixed comparison")
        outcome = search(parent, args.seed, args.budget)
        candidate = outcome.witness if outcome is not None else parent
        gain = score(parent) - score(candidate)
    except (ImportError, OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(
            1,
            f"invalid parent or proposal setup (optional SymPy is required): {error}\n",
        )
    print(f"Exact signed peak reduction: {gain}", file=sys.stderr)
    print(*candidate, sep="\n")


if __name__ == "__main__":
    main()
