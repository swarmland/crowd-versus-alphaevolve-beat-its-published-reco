"""Repair disk clusters using exact low-degree contact equations."""

from fractions import Fraction
from functools import cache
from itertools import combinations

from disk_contacts import support_difference, tangencies, three_disks
from neighborhood_search import pair_residuals, search_batches
from packing_levels import clearance, cluster_indices

SCALES = (8, 10, 12, 15, 20, 25, 35)
CENTER_GRID = 10**44


def propose_centers(circle, neighbors, frame, *, isolate=False):
    x, y, radius = circle
    yield x, y

    def slack(disk):
        u, v, s = disk
        return (u-x)**2 + (v-y)**2 - (s+radius)**2

    active = sorted(neighbors, key=slack)[:4]
    for anchors in combinations(active, 3):
        for center, _ in three_disks(anchors, isolate=isolate):
            yield center
    if not active:
        return

    left, right, bottom, top = frame
    walls = ((1, 0, -1, left), (1, 0, 1, right), (0, 1, -1, bottom), (0, 1, 1, top))

    def distance(wall):
        a, b, c, rhs = wall
        return abs(a*x + b*y + c*radius - rhs)

    ordered = sorted(walls, key=distance)[:2]
    for wall in ordered:
        for first, second in combinations(active, 2):
            for center, _ in tangencies(first, support_difference(first, second), wall,
                                         isolate=isolate):
                yield center
    if ordered[0][:2] != ordered[1][:2]:
        for center, _ in tangencies(active[0], *ordered, isolate=isolate):
            yield center


def polish(trial, index, frame):
    neighbors = trial[:index] + trial[index+1:]
    origin = trial[index]
    result = origin
    left, right, bottom, top = frame
    for x, y in propose_centers(origin, neighbors, frame):
        x, y = (Fraction(round(coordinate * CENTER_GRID), CENTER_GRID)
                for coordinate in (x, y))
        if not (left <= x <= right and bottom <= y <= top):
            continue
        radius = clearance(x, y, neighbors, frame)
        if radius > result[2]:
            result = x, y, radius
    return result


def run(parent, seed, budget, *, frames, check, vectorized=False):
    @cache
    def certify(disks):
        try:
            return check(disks)
        except ValueError:
            return None

    def propose(disks, rng):
        cluster = cluster_indices(disks, rng.randrange(len(disks)), rng.randrange(2, 6))
        fixed = [disk for i, disk in enumerate(disks) if i not in cluster]
        amount = Fraction(rng.randrange(1, 9), 10**rng.choice(SCALES))
        winner, best_score = None, None
        for frame in frames(disks, fixed, amount):
            scratch = list(disks)
            for i in cluster:
                x, y, radius = scratch[i]
                scratch[i] = x, y, radius - min(radius / 16, amount)
            for i in cluster:
                scratch[i] = polish(scratch, i, frame)
            candidate = tuple(scratch)
            achieved = certify(candidate)
            if achieved is not None and (best_score is None or achieved > best_score):
                winner, best_score = candidate, achieved
        return winner

    def estimate(batch):
        return pair_residuals(batch, vectorized=vectorized)

    return search_batches(tuple(parent), seed=seed, budget=budget, batch_size=4, shortlist=3,
                          propose=propose, estimate=estimate, certify=certify, maximize=True)
