"""Propose triangle and hull gradient steps, then certify exact area gains."""
import argparse
from fractions import Fraction
from itertools import combinations
from math import exp, hypot
from pathlib import Path
from random import Random
import sys

from verify import determinant, lower_chain, normalized_area, read_points

sys.path.append(str(Path(__file__).resolve().parents[2]))
from hybrid_lp import maximize_lower_envelope

SCALE = 10**18


def linearized_areas(points):
    ordered = sorted(set(points))
    hull = lower_chain(ordered) + lower_chain(reversed(ordered))
    area = sum(x*v - y*u for (x, y), (u, v) in zip(hull, hull[1:] + hull[:1]))
    if area <= 0 or len(ordered) != len(points):
        return []

    indices = {point: index for index, point in enumerate(points)}
    hull_gradient = [0.0] * (2 * len(points))
    for j, point in enumerate(hull):
        before, after = hull[j-1], hull[(j+1) % len(hull)]
        index = 2 * indices[point]
        hull_gradient[index] = after[1] - before[1]
        hull_gradient[index+1] = before[0] - after[0]

    lines = []
    for i, j, k in combinations(range(len(points)), 3):
        triple = [points[i], points[j], points[k]]
        signed = determinant(*triple)
        level = abs(signed) / area
        sign = 1 if signed > 0 else -1
        gradient = [-level * value / area for value in hull_gradient]
        for index, before, after in ((i, triple[2], triple[1]), (j, triple[0], triple[2]),
                                     (k, triple[1], triple[0])):
            gradient[2*index] += sign * (after[1] - before[1]) / area
            gradient[2*index+1] += sign * (before[0] - after[0]) / area
        lines.append((level, gradient))
    return lines


def propose(lines, rng, limit, *, curvature=0.0):
    best = min(level for level, _ in lines)
    width = len(lines[0][1])
    direction = [0.0] * width
    for level, gradient in lines:
        weight = rng.uniform(0.5, 1.5) * exp((best - level) / limit)
        for index, value in enumerate(gradient):
            direction[index] += weight * value
    norm = hypot(*direction)
    if not norm:
        return [0.0] * width
    direction = [value / norm for value in direction]
    objective = [(level, sum(a*b for a, b in zip(gradient, direction)))
                 for level, gradient in lines]
    step, _ = maximize_lower_envelope(objective, limit, curvature=curvature)
    return [step * value for value in direction]


def accept(points, trial, reference):
    try:
        achieved = normalized_area(trial)
    except ValueError:
        return points, reference
    return (trial, achieved) if achieved > reference else (points, reference)


def coordinate_span(points):
    return max(max(row[axis] for row in points) - min(row[axis] for row in points)
               for axis in (0, 1))


def search(parent, seed, budget, *, curvature=0.0, span=None):
    rng = Random(seed)
    result = parent
    reference = normalized_area(parent)
    x0, y0 = parent[0]
    span = coordinate_span(parent) if span is None else span
    lines = linearized_areas([(float((x-x0)/span), float((y-y0)/span)) for x, y in result])
    for _ in range(budget):
        if not lines:
            break
        displacement = [Fraction(round(value*SCALE), SCALE)*span
                        for value in propose(lines, rng, 10 ** rng.uniform(-14, -5), curvature=curvature)]
        if not any(displacement):
            continue
        trial = [(x + displacement[2*i], y + displacement[2*i+1])
                 for i, (x, y) in enumerate(result)]
        candidate, achieved = accept(result, trial, reference)
        if achieved > reference:
            result, reference = candidate, achieved
            lines = linearized_areas([(float((x-x0)/span), float((y-y0)/span)) for x, y in result])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    try:
        parent = read_points(args.parent)
        initial = normalized_area(parent)
        if initial <= 0:
            raise ValueError("parent has a degenerate triangle")
        result = search(parent, args.seed, args.budget)
        print(f"Exact normalized-area gain: {normalized_area(result) - initial}", file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid parent or refinement: {error}\n")
    for point in result:
        print(*point)
