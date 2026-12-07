"""Coarse-to-fine disk cluster moves with exact algebraic clearances."""

from fractions import Fraction
from math import floor
from random import Random

from algebraic_bounds import sqrt_lower
from resolution_search import run_levels

GRID = 10**48
SCALES = tuple(Fraction(1, 10**exponent) for exponent in (8, 11, 14, 19, 26, 37, 44))
RAYS = ((0, 0), (0, 1), (1, 0), (0, -1), (-1, 0),
        (1, 1), (-1, 1), (1, -1), (-1, -1))


def _slack(left, right):
    x, y, r = left
    u, v, s = right
    return (x-u)**2 + (y-v)**2 - (r+s)**2


def cluster_indices(disks, index, size):
    neighbors = sorted((i for i in range(len(disks)) if i != index),
                       key=lambda i: _slack(disks[index], disks[i]))
    return (index, *neighbors[:size-1])


def translated(disks, cluster, step):
    dx, dy = step
    selected = set(cluster)
    return [(x + dx, y + dy, r) if i in selected else (x, y, r)
            for i, (x, y, r) in enumerate(disks)]


def clearance(x, y, neighbors, frame):
    left, right, bottom, top = frame
    radius = min(x-left, right-x, y-bottom, top-y)
    for u, v, other_radius in neighbors:
        lower = sqrt_lower((x-u)**2 + (y-v)**2, GRID)
        radius = min(radius, lower-other_radius)
    return Fraction(floor(radius * GRID), GRID)


def search(parent, seed, budget, *, frames, check):
    rng = Random(seed)

    def certify(disks):
        try:
            return check(disks)
        except ValueError:
            return None

    def propose(disks, scale):
        index = rng.randrange(len(disks))
        size = 1 + rng.randrange(min(3, len(disks)))
        cluster = cluster_indices(disks, index, size)
        fixed = [disk for i, disk in enumerate(disks) if i not in cluster]
        distance = scale * Fraction(rng.randint(1, 8), 8)
        best, exact = None, sum(disk[2] for disk in disks)
        for frame in frames(disks, fixed, distance):
            for dx, dy in RAYS:
                trial = translated(disks, cluster, (dx * distance, dy * distance))
                for i in cluster:
                    x, y, radius = trial[i]
                    polished = clearance(x, y, trial[:i] + trial[i+1:], frame)
                    if polished > radius:
                        trial[i] = x, y, polished
                if sum(disk[2] for disk in trial) <= exact:
                    continue
                score = certify(trial)
                if score is not None and score > exact:
                    best, exact = trial, score
        return best

    return run_levels(parent, SCALES, budget=budget, propose=propose,
                      certify=certify, maximize=True).witness
