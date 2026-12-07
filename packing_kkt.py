"""Build high-precision disk clearance models and solve exact KKT subproblems."""
from decimal import Decimal, localcontext
from fractions import Fraction
from random import Random

from active_branch import branch
from kkt_polish import solve
from packing_repair import shrink_cluster

GRID = 10**24


def decimal(value):
    return Decimal(value.numerator) / Decimal(value.denominator)


def propose(center, neighbors, walls, rng, limit, *, nodes=None):
    with localcontext() as ctx:
        ctx.prec = 70
        x, y = map(decimal, center)
        left, right, bottom, top = map(decimal, walls)
        lines = [(x-left, 1, 0), (right-x, -1, 0), (y-bottom, 0, 1), (top-y, 0, -1)]
        for u, v, radius in neighbors:
            dx, dy = x - decimal(u), y - decimal(v)
            length = (dx*dx + dy*dy).sqrt()
            lines.append((length - decimal(radius), dx / length, dy / length) if length
                         else (-decimal(radius), 0, 0))

        minimum = min(value for value, _, _ in lines)
        width = decimal(limit)
        gx, gy = Decimal(0), Decimal(0)
        for value, dx, dy in lines:
            weight = rng.randrange(500, 1501) / (1 + (value-minimum)/width)**4
            gx += weight*dx
            gy += weight*dy
        length = (gx*gx + gy*gy).sqrt()
        if length:
            direction = Fraction(gx/length), Fraction(gy/length)
        else:
            direction = Fraction(0), Fraction(0)

    dx, dy = direction
    model = [(Fraction(value), Fraction(a)*dx + Fraction(b)*dy) for value, a, b in lines]
    if nodes is None:
        step, _ = solve(model, limit, curvature=Fraction(3, 4))
    else:
        step = branch(model, limit, curvature=Fraction(3, 4), nodes=nodes).step
    radius = min(value + slope*step for value, slope in model)
    return center[0] + dx*step, center[1] + dy*step, radius - Fraction(2, GRID)


def polish(parent, seed, budget, frame, certify_move, hop=False):
    rng = Random(seed)
    result = list(parent)
    focus = range(len(result))
    if hop and budget and rng.randrange(3) == 0:
        result, focus = shrink_cluster(result, rng)
    walls = frame(parent)
    for _ in range(budget):
        index = rng.choice(focus)
        current = result[index]
        others = result[:index] + result[index+1:]
        trial = propose(current[:2], others, walls, rng, Fraction(1, 10**rng.randrange(10, 21)))
        result[index] = certify_move(trial, current, others, scale=GRID)
    return result
