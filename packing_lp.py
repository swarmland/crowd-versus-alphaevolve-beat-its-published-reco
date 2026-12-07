"""Predict clearance gains along a gradient step for one movable disk."""
from math import exp, hypot

from hybrid_lp import maximize_lower_envelope


def propose_disk(center, others, walls, rng, limit, padding, *, curvature=0.0):
    x, y = center
    left, right, bottom, top = walls
    constraints = [
        (x - left, 1.0, 0.0), (right - x, -1.0, 0.0),
        (y - bottom, 0.0, 1.0), (top - y, 0.0, -1.0),
    ]
    for u, v, radius in others:
        dx, dy = x - u, y - v
        distance = hypot(dx, dy)
        if distance:
            constraints.append((distance - radius, dx / distance, dy / distance))
        else:
            constraints.append((-radius, 0.0, 0.0))

    minimum = min(value for value, _, _ in constraints)
    gx, gy = 0.0, 0.0
    for value, dx, dy in constraints:
        weight = rng.uniform(0.5, 1.5) * exp((minimum - value) / limit)
        gx += weight * dx
        gy += weight * dy
    norm = hypot(gx, gy)
    if norm == 0:
        return x, y, minimum - padding

    direction = gx / norm, gy / norm
    lines = [(value, dx * direction[0] + dy * direction[1]) for value, dx, dy in constraints]
    step, _ = maximize_lower_envelope(lines, limit, curvature=curvature)
    radius = min(value + slope * step for value, slope in lines)
    return x + step * direction[0], y + step * direction[1], radius - padding
