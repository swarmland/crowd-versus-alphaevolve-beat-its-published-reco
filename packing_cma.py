"""Rank disk-center trials with CMA-ES, then refine and certify them."""
from fractions import Fraction
from math import hypot

from cma_proposals import minimize
from packing_kkt import GRID, propose


def center_clearance(x, y, neighbors, walls):
    left, right, bottom, top = walls
    return min(x-left, right-x, y-bottom, top-y,
               *(hypot(x-u, y-v)-radius for u, v, radius in neighbors))


def coordinates(point, center, limit):
    return tuple(x + Fraction(max(-1.0, min(1.0, offset)))*limit for x, offset in zip(center, point))


def search_centers(parent, rng, budget, frame, certify_move):
    result = list(parent)
    walls = frame(parent)
    approx_frame = tuple(map(float, walls))
    for start in range(0, budget, 8):
        index = rng.randrange(len(result))
        current = result[index]
        others = result[:index] + result[index+1:]
        approx_others = [tuple(map(float, other)) for other in others]
        center = current[:2]
        limit = Fraction(1, 10**rng.randrange(9, 21))

        def objective(offset):
            x, y = coordinates(offset, center, limit)
            return -center_clearance(float(x), float(y), approx_others, approx_frame)

        selected = minimize(objective, (0, 0), 0.6, min(8, budget-start), rng.getrandbits(64))
        cma_center = coordinates(selected.point, center, limit)
        for trial_center in (cma_center, center):
            trial = propose(trial_center, others, walls, rng, limit, nodes=8)
            result[index] = certify_move(trial, result[index], others, scale=GRID)
    return result
