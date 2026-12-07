"""Round near-contact disk moments and polish exact rational center steps."""

from fractions import Fraction
from math import floor, isqrt
from random import Random

from contact_moments import contact_signs
from packing_map import distance_lower
from rational_polish import polish

GRID = 10**40


def _rounded(value):
    return Fraction(round(value * GRID), GRID)


def _walls(x, y, frame):
    left, right, bottom, top = frame
    return x-left, right-x, y-bottom, top-y


def clearance(x, y, neighbors, frame):
    """Round every pair distance downward by integer square root."""
    limit = min(_walls(x, y, frame))
    for u, v, radius in neighbors:
        scaled = ((x-u)**2 + (y-v)**2) * GRID**2
        distance = Fraction(isqrt(scaled.numerator // scaled.denominator), GRID)
        limit = min(limit, distance - radius)
    return Fraction(floor(limit * GRID), GRID)


def rounded_moves(current, others, frames, limit, rng):
    x, y, _ = current
    narrow = min(frames, key=lambda frame: frame[1] - frame[0])
    wide = max(frames, key=lambda frame: frame[1] - frame[0])
    gradient_width = (Fraction(right-left, 2*limit)
                      for left, right in zip(_walls(x, y, narrow),
                                             _walls(x, y, wide), strict=True))
    axes = ((1, 0), (-1, 0), (0, 1), (0, -1))
    active = list(zip(_walls(x, y, frames[0]),
                      [(dx, dy, w) for (dx, dy), w in zip(axes, gradient_width, strict=True)],
                      strict=True))
    for u, v, r in others:
        dx, dy = x-u, y-v
        distance = distance_lower(dx*dx + dy*dy)
        gradient = (dx/distance, dy/distance, 0) if distance else (0, 0, 0)
        active.append((distance-r, gradient))
    gradients = [gradient for _, gradient in sorted(active)[:6]]
    moves = []
    for dx, dy, width_direction in contact_signs(gradients, rng, rounds=4):
        frame = wide if width_direction > 0 else narrow
        moves.extend((frame, direction) for direction in ((dx, dy), (dx, 0), (0, dy)))
    return tuple(dict.fromkeys(moves))


def search(parent, seed, budget, *, frames, certify_move):
    rng = Random(seed)
    result = list(parent)
    for _ in range(budget):
        index = rng.randrange(len(result))
        initial = result[index]
        others = result[:index] + result[index+1:]
        x, y, radius = initial
        limit = Fraction(1, 10**rng.randrange(11, 31))
        options = tuple(frames(result, others, limit))
        for frame, (dx, dy) in rounded_moves(initial, others, options, limit, rng):
            def coords(step):
                return _rounded(x + step*dx), _rounded(y + step*dy)

            def certify(step):
                trial = clearance(*coords(step), others, frame)
                if not step:
                    return max(radius, trial)
                return trial if trial > 0 else None

            refined = polish(certify, 0, limit, budget=8, levels=5, maximize=True)
            trial = (*coords(refined.step), refined.score)
            result[index] = certify_move(trial, result[index], others, scale=GRID)
    return result
