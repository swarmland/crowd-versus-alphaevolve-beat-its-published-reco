"""Search kissing extensions with angular gradients and a bounded linear program."""
import argparse
from math import exp
from pathlib import Path
from random import Random
import sys

from check_candidate import read_vectors, squared_norm, validate_angles
from seeded_search import certify_trial, dot, unit

sys.path.append(str(Path(__file__).resolve().parents[2]))
from hybrid_lp import maximize_lower_envelope


def gradient_step(direction, incumbent, limit, *, curvature=0.0):
    pairs = [(dot(direction, point), point) for point in incumbent]
    closest = sorted(pairs, key=lambda pair: pair[0], reverse=True)[:8]
    # Weight the closest constraints so distant opposite directions cannot
    # cancel the tangent gradient of a violated angle.
    weighted = [(exp(32 * (cosine - closest[0][0])), cosine, point)
                for cosine, point in closest]
    tangent = tuple(
        sum(weight * (cosine * x - point[axis]) for weight, cosine, point in weighted)
        for axis, x in enumerate(direction)
    )
    if not any(tangent):
        return direction, 0.0
    gradient = unit(tangent)
    lines = [(0.5 - cosine, -dot(gradient, point)) for cosine, point in pairs]
    step, _ = maximize_lower_envelope(lines, limit, curvature=curvature)
    return unit(tuple(x + step * g for x, g in zip(direction, gradient))), step


def extend(points, seed, budget, *, curvature=0.0, first_direction=None):
    rng = Random(seed)
    result = list(points)
    exact = [(point, squared_norm(point)) for point in points]
    normalized = [unit(point) for point in points]
    dimension = len(points[0])
    direction = ()
    for trial in range(budget):
        if trial == 0 and first_direction:
            direction = unit(first_direction)
        elif not direction or trial % 24 == 0:
            direction = unit(tuple(rng.uniform(-1, 1) for _ in range(dimension)))
        candidate = certify_trial(direction, exact, scale=10**12)
        if candidate:
            exact.append((candidate, squared_norm(candidate)))
            result.append(candidate)
            normalized.append(unit(candidate))
            direction = ()
            continue
        limit = 0.3 / (1 + trial % 24 / 4)
        direction, step = gradient_step(direction, normalized, limit, curvature=curvature)
        if step == 0:
            direction = ()
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    parent = read_vectors(args.parent)
    validate_angles(parent)
    candidate = extend(parent, args.seed, args.budget)
    print(f"Exact direction count {len(candidate)} versus archive {len(parent)} "
          f"after {args.budget} proposals.", file=sys.stderr)
    for point in candidate:
        print(*point)
