"""Find exact active-area intersections for bounded point repairs."""

import argparse
from fractions import Fraction
from functools import cache
from itertools import combinations
from pathlib import Path
import sys

from hybrid import coordinate_span
from verify import determinant, normalized_area, read_points

sys.path.append(str(Path(__file__).resolve().parents[2]))
from contact_elimination import inspect_contacts
from neighborhood_search import search_batches

GRID = 10**45
SCALES = (8, 11, 14, 18, 22, 27, 32, 37)


def shifted(points, first, second, u, v):
    return tuple(
        (x + u * a + v * c, y + u * b + v * d)
        for (x, y), (a, b), (c, d) in zip(points, first, second, strict=True)
    )


def area_polynomial(points, first, second, indices, sign):
    def measure(u, v):
        rows = shifted(points, first, second, u, v)
        return sign * determinant(*(rows[i] for i in indices))

    center = measure(0, 0)
    right, left = measure(1, 0), measure(-1, 0)
    top, bottom = measure(0, 1), measure(0, -1)
    return {
        (0, 0): center,
        (1, 0): Fraction(right - left, 2),
        (0, 1): Fraction(top - bottom, 2),
        (2, 0): Fraction(right + left, 2) - center,
        (0, 2): Fraction(top + bottom, 2) - center,
        (1, 1): measure(1, 1) - right - top + center,
    }


def intersections(points, first, second, active):
    rows = [
        area_polynomial(points, first, second, indices, sign)
        for indices, sign in active
    ]
    equations = [{key: a[key] - b[key] for key in a} for a, b in zip(rows, rows[1:])]
    analysis = inspect_contacts(equations, 2, -1, 1, bits=48)
    for root in analysis.roots:
        u, v = tuple((lo + hi) / 2 for lo, hi in root.coordinates)
        if abs(u) <= 1 and abs(v) <= 1:
            yield u, v


def direction(points, active, step, rng):
    row = [Fraction(0)] * (2 * len(points))
    focused = sorted({index for indices, _ in active for index in indices})
    for point in rng.sample(focused, min(len(focused), rng.randint(1, 3))):
        row[2 * point + rng.randrange(2)] = step * rng.choice((-1, 1))
    return tuple(zip(row[::2], row[1::2], strict=True))


def search(parent, seed, budget):
    original = normalized_area(parent)
    if original <= 0:
        raise ValueError("the parent must have positive minimum triangle area")
    ox, oy = parent[0]
    span = coordinate_span(parent)
    base = tuple(((x - ox) / span, (y - oy) / span) for x, y in parent)
    triangles = tuple(combinations(range(len(base)), 3))

    @cache
    def exact(points):
        try:
            value = normalized_area(points)
        except ValueError:
            return None
        return value if value > 0 else None

    @cache
    def active(points):
        areas = [determinant(*(points[i] for i in item)) for item in triangles]
        indices = sorted(range(len(areas)), key=lambda i: abs(areas[i]))[:4]
        return tuple((triangles[i], 1 if areas[i] > 0 else -1) for i in indices)

    def propose(points, rng):
        near = active(points)
        step = Fraction(rng.randrange(1, 9), 10 ** rng.choice(SCALES))
        first, second = (direction(points, near, step, rng) for _ in range(2))
        tests = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1)]
        if rng.randrange(4) == 0:
            tests.extend(intersections(points, first, second, near[:3]))
        best = None
        best_score = exact(points)
        for u, v in tests:
            trial = shifted(points, first, second, u, v)
            rounded = tuple(
                tuple(Fraction(round(x * GRID), GRID) for x in row) for row in trial
            )
            value = exact(rounded)
            if value is not None and value > best_score:
                best, best_score = rounded, value
        return best

    result = search_batches(
        base,
        seed=seed,
        budget=budget,
        batch_size=4,
        shortlist=4,
        propose=propose,
        estimate=lambda rows: [exact(row) for row in rows],
        certify=exact,
        maximize=True,
    )
    actual = tuple((ox + x * span, oy + y * span) for x, y in result.witness)
    return actual if result.accepted else parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    try:
        parent = read_points(args.parent)
        result = search(parent, args.seed, args.budget)
    except (ImportError, OSError, ValueError) as error:
        parser.exit(
            1,
            f"invalid parent or proposal setup (optional SymPy is required): {error}\n",
        )
    print(
        f"Exact normalized area gain: {normalized_area(result)-normalized_area(parent)}",
        file=sys.stderr,
    )
    for point in result:
        print(*point)


if __name__ == "__main__":
    main()
