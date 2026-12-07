"""Choose disk repair rays and frames, then correct active contact distances."""

from fractions import Fraction
from itertools import product
from math import floor
from random import Random

from active_milp import Ray, select
from contact_homotopy import track_contact
from packing_map import BRACKET_GRID, distance_lower

GRID = 10**35
DIRECTIONS = tuple((x, y) for x, y in product((-1, 0, 1), repeat=2) if x or y)


def _rounded(value):
    return Fraction(round(value * GRID), GRID)


def _wall_rows(center, direction, frame):
    x, y = center
    dx, dy = direction
    left, right, bottom, top = frame
    return ((x - left, dx), (right - x, -dx), (y - bottom, dy), (top - y, -dy))


def _pair_data(center, neighbors):
    x, y = center
    data = []
    for u, v, radius in neighbors:
        dx, dy = x - u, y - v
        squared = dx**2 + dy**2
        data.append((dx, dy, squared, distance_lower(squared), radius))
    return data


def _contact_lower(squared, lower):
    if not lower:
        return lower
    polynomial = (lower**2 - squared, 2*lower, 1)
    corrected = track_contact(polynomial, 0, Fraction(2, BRACKET_GRID))
    if corrected.parameter < 1:
        return lower
    distance = floor((lower + corrected.step) * GRID)
    for tick in (distance, distance - 1):
        candidate = Fraction(tick, GRID)
        if candidate >= lower and candidate**2 <= squared:
            return candidate
    return lower


def clearance(center, neighbors, frame):
    wall = min(value for value, _ in _wall_rows(center, (0, 0), frame))
    pairs = _pair_data(center, neighbors)
    coarse = min(wall, *(lower-radius for _, _, _, lower, radius in pairs))
    tolerance = Fraction(1, BRACKET_GRID)
    corrected_pairs = (_contact_lower(squared, lower) - other_radius
                       for _, _, squared, lower, other_radius in pairs
                       if lower - other_radius <= coarse + tolerance)
    radius = min(wall, min(corrected_pairs, default=wall))
    return Fraction(floor(radius * GRID), GRID)


def search(parent, seed, budget, *, frames, certify_move):
    rng = Random(seed)
    result = list(parent)
    for _ in range(budget):
        index = rng.randrange(len(result))
        current = result[index]
        others = result[:index] + result[index+1:]
        limit = Fraction(1, 10**rng.randrange(11, 31))
        candidates = [(frame, direction) for frame in frames(result, others, limit)
                      for direction in DIRECTIONS]
        center = current[:2]
        data = _pair_data(center, others)
        rays = []
        for frame, (dx, dy) in candidates:
            walls = _wall_rows(center, (dx, dy), frame)
            disks = tuple((lower-radius, (x*dx+y*dy) / lower if lower else 0)
                          for x, y, _, lower, radius in data)
            rays.append(Ray(limit, walls + disks))
        model = select(tuple(rays), max_rays=24)
        frame, (dx, dy) = candidates[model.ray]
        moves = [(_rounded(current[0]), _rounded(current[1])), (_rounded(current[0] + dx * model.step),
                                           _rounded(current[1] + dy * model.step))]
        for point in dict.fromkeys(moves):
            radius = clearance(point, others, frame)
            result[index] = certify_move((*point, radius), result[index], others, scale=GRID)
    return result
