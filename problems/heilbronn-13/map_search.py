"""Explore Heilbronn triangle and hull cells and polish active area crossings."""

import argparse
from fractions import Fraction
from functools import cache
from itertools import combinations
from pathlib import Path
import sys

from hybrid import coordinate_span, linearized_areas
from polish import exact_direction
from verify import determinant, lower_chain, normalized_area, read_points

sys.path.append(str(Path(__file__).resolve().parents[2]))
from interval_newton import enclose_root
from map_elites import search as map_elites

GRID = 10**30


def shifted(points, direction, t):
    return tuple((x + t * dx, y + t * dy)
                 for (x, y), (dx, dy) in zip(points, direction, strict=True))


def evaluate(poly, t):
    constant, slope, curvature = poly
    return constant + t * (slope + t * curvature)


def polynomial(minus, zero, plus):
    return zero, Fraction(plus - minus, 2), Fraction(plus + minus, 2) - zero


def crossing(left, right):
    difference = tuple(a - b for a, b in zip(left, right, strict=True))
    if difference[0] * sum(difference) < 0:
        return enclose_root(difference, 0, 1, steps=6, bits=48)


def midpoint_crossing(left, right):
    root = crossing(left, right)
    if root is not None:
        return (root.lower + root.upper) / 2


def polish_step(points, direction, active, hull, *, crossing_point=midpoint_crossing,
                provisional=Fraction(0)):
    plus, minus = shifted(points, direction, 1), shifted(points, direction, -1)

    def signed_area(rows, indices):
        return determinant(*(rows[index] for index in indices))

    def area(rows):
        region = [rows[index] for index in hull]
        return sum(determinant((0, 0), a, b) for a, b in
                   zip(region, region[1:] + region[:1]))

    triangles = []
    for indices in active:
        reference = signed_area(points, indices)
        sign = 1 if reference >= 0 else -1
        triangles.append(polynomial(sign * signed_area(minus, indices),
                                    abs(reference), sign * signed_area(plus, indices)))
    hull_area = polynomial(area(minus), area(points), area(plus))
    trials = [Fraction(0), Fraction(1), provisional]
    for left, right in combinations(triangles, 2):
        contact = crossing_point(left, right)
        if contact is not None:
            trials.append(contact)

    def objective(t):
        divisor = evaluate(hull_area, t)
        if divisor <= 0:
            return Fraction(-1)
        return min(evaluate(p, t) for p in triangles) / divisor

    return max(trials, key=objective)


def search(parent, seed, budget):
    initial = normalized_area(parent)
    if initial <= 0:
        raise ValueError("parent has a degenerate triangle")
    if not budget:
        return parent
    ox, oy = parent[0]
    span = coordinate_span(parent)
    start = tuple(((x-ox)/span, (y-oy)/span) for x, y in parent)
    triples = tuple(combinations(range(len(start)), 3))

    @cache
    def hull_indices(points):
        ordered = sorted(set(points))
        hull = lower_chain(ordered) + lower_chain(reversed(ordered))
        return tuple(points.index(point) for point in hull)

    @cache
    def model(points):
        return linearized_areas(points)

    def describe(points):
        indices = hull_indices(points)
        hull = [points[i] for i in indices]
        area = sum(determinant((0, 0), a, b) for a, b in zip(hull, hull[1:] + hull[:1]))
        levels = [abs(determinant(points[i], points[j], points[k])) for i, j, k in triples]
        lead = min(range(len(levels)), key=levels.__getitem__)
        cutoff = levels[lead] + area / 10**13
        near = min(4, sum(level <= cutoff for level in levels))
        return len(hull), near, lead // 24

    def propose(points, rng):
        lines = model(points)
        if not lines:
            return points
        active = sorted(range(len(lines)), key=lambda i: lines[i][0])[:6]
        limit = Fraction(1, 10**rng.randrange(11, 24))
        vector = exact_direction(lines, rng, limit)
        delta = [Fraction(round(value * limit * GRID), GRID) for value in vector]
        direction = tuple(zip(delta[::2], delta[1::2], strict=True))
        t = polish_step(points, direction, [triples[i] for i in active],
                        hull_indices(points))
        return shifted(points, direction, t)

    def certify(points):
        try:
            result = normalized_area(points)
        except ValueError:
            return None
        return result if result > 0 else None

    elites = map_elites(start, describe=describe, propose=propose, certify=certify,
                       seed=seed, budget=budget, maximize=True, pool_size=3)
    champion = max(elites, key=lambda elite: elite.score)
    if champion.score <= initial:
        return parent
    return [(ox + x*span, oy + y*span) for x, y in champion.candidate]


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
        candidate = search(parent, args.seed, args.budget)
        print(f"Exact MAP-Elites area gain: {normalized_area(candidate) - normalized_area(parent)}",
              file=sys.stderr)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid points or contact refinement: {error}\n")
    for point in candidate:
        print(*point)
