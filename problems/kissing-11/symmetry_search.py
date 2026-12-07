"""Search exact kissing basins with signed permutations, CMA-ES and active refinement."""
import argparse
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from random import Random
import sys

from check_candidate import read_vectors, squared_norm, validate_angles
from polish import polish_direction, unit as decimal_unit
from seeded_search import certify_trial, dot, unit

from cma_proposals import minimize


def symmetric(points, rng):
    order = list(range(len(points[0])))
    rng.shuffle(order)
    signs = [rng.choice((-1, 1)) for _ in order]
    return [tuple(sign*point[index] for sign, index in zip(signs, order)) for point in points]


def search(parent, seed, budget):
    rng = Random(seed)
    result = symmetric(parent, rng)
    exact = [(point, squared_norm(point)) for point in result]
    normalized = [unit(point) for point in result]
    with localcontext() as ctx:
        ctx.prec = 70
        precise = [decimal_unit(tuple(map(Decimal, point))) for point in result]
        for start in range(0, budget, 32):
            mean = unit(tuple(rng.uniform(-1, 1) for _ in result[0]))

            def objective(trial):
                direction = unit(trial)
                return max(dot(direction, point) for point in normalized) if any(direction) else 1.0

            proposal = minimize(objective, mean, 0.35, min(32, budget-start), rng.getrandbits(64))
            direction = decimal_unit(tuple(map(Decimal, proposal.point)))
            for _ in range(4):
                point = certify_trial(direction, exact, scale=10**13)
                if point:
                    result.append(point)
                    exact.append((point, squared_norm(point)))
                    normalized.append(unit(point))
                    precise.append(decimal_unit(tuple(map(Decimal, point))))
                    break
                direction, step = polish_direction(direction, precise, Fraction(1, 5), nodes=8)
                if not step:
                    break
    return result if len(result) > len(parent) else parent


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
    result = search(parent, args.seed, args.budget)
    validate_angles(result)
    print(f"Exact direction count {len(result)} versus novelty-KKT parent {len(parent)}.", file=sys.stderr)
    for row in result:
        print(*row)
