"""Polish angular proposals with high-precision models and exact KKT steps."""
import argparse
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from random import Random
import sys

from check_candidate import read_vectors, squared_norm, validate_angles
from refine import replace_direction
from seeded_search import certify_trial, dot

sys.path.append(str(Path(__file__).resolve().parents[2]))
from active_branch import branch
from kkt_polish import solve


def unit(vector):
    norm = sum(x*x for x in vector).sqrt()
    return tuple(x/norm for x in vector) if norm else vector


def polish_direction(direction, incumbent, limit, *, nodes=None):
    pairs = [(dot(direction, point), point) for point in incumbent]
    closest = sorted(pairs, reverse=True)[:8]
    peak = closest[0][0]
    weighted = [((32*(value-peak)).exp(), value, point) for value, point in closest]
    gradient = tuple(
        sum(weight*(value*x-point[i]) for weight, value, point in weighted)
        for i, x in enumerate(direction)
    )
    if not any(gradient):
        return direction, Fraction(0)
    tangent = unit(gradient)
    lines = [(Decimal("0.5") - value, -dot(point, tangent)) for value, point in pairs]
    if nodes is None:
        step, _ = solve(lines, limit, curvature=Fraction(3, 4))
    else:
        step = branch(lines, limit, curvature=Fraction(3, 4), nodes=nodes).step
    length = Decimal(step.numerator)/Decimal(step.denominator)
    return unit(tuple(x + length*g for x, g in zip(direction, tangent))), step


def search(parent, seed, budget, hop=False):
    rng = Random(seed)
    result = list(parent)
    norms = list(map(squared_norm, result))
    dimension = len(parent[0])
    if hop and budget:
        for _ in range(min(4, budget)):
            index = rng.randrange(len(result))
            axis = rng.randrange(dimension)
            candidate = list(result[index])
            candidate[axis] += rng.choice((-1, 1))
            replace_direction(result, norms, index, tuple(candidate))

    with localcontext() as ctx:
        ctx.prec = 70
        normalized = [unit(tuple(map(Decimal, point))) for point in result]
        exact = list(zip(result, norms))
        direction = ()
        for trial in range(budget):
            if not direction or trial % 16 == 0:
                direction = unit(tuple(Decimal(rng.randrange(-10**6, 10**6+1)) for _ in range(dimension)))
            point = certify_trial(direction, exact, scale=10**13)
            if point:
                result.append(point)
                exact.append((point, squared_norm(point)))
                normalized.append(unit(tuple(map(Decimal, point))))
                direction = ()
                continue
            direction, step = polish_direction(direction, normalized, Fraction(3, 10+trial%16))
            if not step:
                direction = ()
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=16)
    parser.add_argument("--hop", action="store_true")
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    parent = read_vectors(args.parent)
    validate_angles(parent)
    result = search(parent, args.seed, args.budget, args.hop)
    validate_angles(result)
    print(f"Exact polished count: {len(result)}; repair reference: {len(parent)}", file=sys.stderr)
    for row in result:
        print(*row)
