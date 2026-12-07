"""Loosen small disk neighborhoods and keep only exact complete gains."""
from fractions import Fraction
from random import Random


def shrink_cluster(disks, rng):
    x, y, _ = rng.choice(disks)
    focus = sorted(range(len(disks)), key=lambda j: (disks[j][0]-x)**2 + (disks[j][1]-y)**2)[:2]
    decrement = Fraction(1, 10**rng.randint(8, 11))
    scratch = list(disks)
    for index in focus:
        u, v, radius = scratch[index]
        scratch[index] = u, v, radius - min(radius / 10, decrement)
    return scratch, focus


def repair_packing(parent, seed, budget, propose, certify):
    rng = Random(seed)
    best, exact = parent, certify(parent)
    for start in range(0, budget, 32):
        scratch, focus = shrink_cluster(best, rng)
        candidate = propose(scratch, rng.getrandbits(64), min(32, budget-start),
                            curvature=0.75, focus=focus)
        try:
            achieved = certify(candidate)
        except ValueError:
            continue
        if achieved > exact:
            best, exact = candidate, achieved
    return best
