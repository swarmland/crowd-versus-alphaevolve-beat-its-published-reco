"""Explore signed height profiles and polish mass-preserving peak crossings."""

import argparse
from fractions import Fraction
from functools import cache
from itertools import combinations
from pathlib import Path
import sys

from compare import radix_score
from hybrid import quantize
from polish import exact_direction
from verify import convolve, integer_heights, score

from interval_newton import enclose_root
from map_elites import search as map_elites

GRID_MASS = 10**30


def coefficient(left, right, index):
    return sum(left[i] * right[index-i]
               for i in range(max(0, index-len(right)+1), min(len(left), index+1)))


def signed_peak(heights, delta, index, base):
    sign = 1 if base >= 0 else -1
    return (abs(base), sign * 2 * coefficient(heights, delta, index),
            sign * coefficient(delta, delta, index))


def evaluate(poly, t):
    constant, slope, curvature = poly
    return constant + t * (slope + t * curvature)


def midpoint_crossing(left, right):
    difference = tuple(a - b for a, b in zip(left, right, strict=True))
    if difference[0] * sum(difference) < 0:
        root = enclose_root(difference, 0, 1, steps=6, bits=48)
        return (root.lower + root.upper) / 2


def polish_step(peaks, *, crossing_point=midpoint_crossing, provisional=Fraction(0)):
    trials = [Fraction(0), Fraction(1), provisional]
    for _, slope, curvature in peaks:
        if curvature:
            critical = Fraction(-slope, 2 * curvature)
            if 0 < critical < 1:
                trials.append(critical)
    for left, right in combinations(peaks, 2):
        contact = crossing_point(left, right)
        if contact is not None:
            trials.append(contact)
    return min(trials, key=lambda t: max(evaluate(peak, t) for peak in peaks))


def describe(heights, dominant):
    transitions = sum((a >= 0) != (b >= 0) for a, b in zip(heights, heights[1:]))
    return dominant // 8, transitions // 2, sum(height > 0 for height in heights) // 4


def search(parent, seed, budget):
    initial = score(parent)
    if not budget:
        return parent, initial
    signed_mass = sum(parent)
    mass = abs(signed_mass)
    scale = max(1, (GRID_MASS + mass - 1) // mass)
    if signed_mass < 0:
        scale = -scale
    start = tuple(height * scale for height in parent)

    @cache
    def coefficients(heights):
        return convolve(heights)

    def propose(state, rng):
        heights, _ = state
        samples = coefficients(heights)
        active = sorted(range(len(samples)), key=lambda k: abs(samples[k]), reverse=True)[:8]
        limit = Fraction(1, 10**rng.randrange(11, 24))
        direction = exact_direction(heights, samples, rng, limit)
        extent = max(map(abs, direction))
        if not extent:
            return state
        endpoint = quantize(heights, [limit * Fraction(value, extent) for value in direction])
        delta = [candidate - base for candidate, base in zip(endpoint, heights, strict=True)]
        peaks = [signed_peak(heights, delta, index, samples[index]) for index in active]
        t = polish_step(peaks)
        mass = sum(heights)
        candidate = tuple(quantize(heights, [t * Fraction(move, mass) for move in delta]))
        dominant = active[max(range(len(peaks)), key=lambda i: evaluate(peaks[i], t))]
        return candidate, describe(candidate, dominant)

    def certify(state):
        heights, _ = state
        try:
            achieved = score(heights)
            return achieved if radix_score(heights) == achieved else None
        except ValueError:
            return None

    first = coefficients(start)
    dominant = max(range(len(first)), key=lambda k: abs(first[k]))
    elites = map_elites((start, describe(start, dominant)), describe=lambda state: state[1],
                       propose=propose, certify=certify, seed=seed, budget=budget,
                       maximize=False, pool_size=4)
    champion = min(elites, key=lambda elite: elite.score)
    if champion.score < initial:
        return list(champion.candidate[0]), champion.score
    return parent, initial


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
        print(f"Exact MAP-Elites peak reduction: {score(parent) - exact}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid witness or peak refinement: {error}\n")
    print(*best, sep="\n")
