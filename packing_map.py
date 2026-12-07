"""Map disk-contact neighborhoods and refine pair clearances exactly."""

from fractions import Fraction
from math import floor, isqrt

from interval_newton import enclose_root
from map_elites import search as map_elites
from packing_kkt import propose as propose_center

BRACKET_GRID = 10**18
CENTER_GRID = 10**30
CONTACT_TOLERANCE = Fraction(1, 100_000)


def _distance_lower(squared):
    scaled = squared * BRACKET_GRID**2
    return Fraction(isqrt(scaled.numerator // scaled.denominator), BRACKET_GRID)


def disk_clearance(x, y, neighbors, walls):
    """Return a conservative exact radius and its disk and wall contact counts."""
    left, right, bottom, top = walls
    wall_clearances = (x - left, right - x, y - bottom, top - y)
    pairs = []
    for u, v, radius in neighbors:
        squared = (x-u)**2 + (y-v)**2
        pairs.append((squared, radius, _distance_lower(squared)))

    width = Fraction(1, BRACKET_GRID)
    coarse_radius = min(*wall_clearances, *(lo-r for _, r, lo in pairs))
    radius = min(wall_clearances)
    for squared, neighbor_radius, lower in pairs:
        if lower - neighbor_radius <= coarse_radius + width:
            # Every other pair has a lower bound greater than the lowest
            # coarse clearance plus its entire interval width.
            contact = enclose_root((-squared, 0, 1), lower, lower + width,
                                   bits=110, steps=6)
            radius = min(radius, contact.lower - neighbor_radius)
    near_pairs = sum(lo-r <= radius + CONTACT_TOLERANCE for _, r, lo in pairs)
    near_walls = sum(clearance <= radius + CONTACT_TOLERANCE
                     for clearance in wall_clearances)
    return Fraction(floor(radius * CENTER_GRID), CENTER_GRID), (near_pairs, near_walls)


def search(parent, seed, budget, *, frame, check, features):
    """Rank single-disk proposals by neighborhoods, then certify whole packings."""
    initial_score = check(parent)
    if not budget:
        return parent

    def propose(state, rng):
        disks, _ = state
        index = rng.randrange(len(disks))
        current = disks[index]
        others = disks[:index] + disks[index+1:]
        walls = frame(disks)
        limit = Fraction(1, 10**rng.randrange(10, 25))
        if rng.randrange(4):
            x, y, _ = propose_center(current[:2], others, walls, rng, limit, nodes=8)
            x = Fraction(round(x * CENTER_GRID), CENTER_GRID)
            y = Fraction(round(y * CENTER_GRID), CENTER_GRID)
        else:
            x, y = current[:2]
        radius, contacts = disk_clearance(x, y, others, walls)
        if radius > current[2]:
            disks = disks[:index] + ((x, y, radius),) + disks[index+1:]
        return disks, contacts + features(disks)

    def certify(state):
        try:
            return check(state[0])
        except ValueError:
            return None

    initial = tuple(parent), (0, 0) + features(parent)
    elites = map_elites(initial, describe=lambda state: state[1], propose=propose,
                       certify=certify, seed=seed, budget=budget, maximize=True,
                       pool_size=4)
    champion = max(elites, key=lambda elite: elite.score)
    return list(champion.candidate[0]) if champion.score > initial_score else parent
