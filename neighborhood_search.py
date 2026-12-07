"""Search ordered batches of proposals and accept only full exact certificates."""

from dataclasses import dataclass
from fractions import Fraction
from math import isfinite
from random import Random
from typing import Generic, TypeVar

Witness = TypeVar("Witness")


@dataclass(frozen=True)
class NeighborhoodResult(Generic[Witness]):
    witness: Witness
    score: Fraction
    proposals: int
    shortlisted: int
    accepted: int


def pair_residuals(batch, *, vectorized=False):
    """Rank disks by their least squared separation residual in each batch entry."""
    if not batch:
        return ()
    count = len(batch[0])
    if count < 2 or any(len(pack) != count or any(len(row) != 3 for row in pack)
                        for pack in batch):
        raise ValueError("batch entries must use the same number of at least two disks")
    if vectorized:
        import numpy as np

        array = np.asarray(batch, dtype=np.float64)
        left, right = np.triu_indices(count, k=1)
        dx = array[:, left, 0] - array[:, right, 0]
        dy = array[:, left, 1] - array[:, right, 1]
        radii = array[:, left, 2] + array[:, right, 2]
        return tuple(np.min(dx*dx + dy*dy - radii*radii, axis=1))
    scores = []
    for packing in batch:
        rows = [tuple(map(float, row)) for row in packing]
        scores.append(min(
            (x-u)**2 + (y-v)**2 - (r+s)**2
            for j, (x, y, r) in enumerate(rows)
            for u, v, s in rows[:j]
        ))
    return tuple(scores)


def search_batches(initial, *, seed, budget, batch_size, shortlist,
                   propose, estimate, certify, maximize):
    """Count proposal slots before screening and require strict exact gains.

    Each proposal receives the batch's incumbent and a seeded random source.
    Larger estimates rank higher. Ties keep proposal order, and a failed
    proposal still consumes its slot. Return None from the full checker for
    infeasible candidates.
    """
    if budget < 0 or batch_size < 1 or not 1 <= shortlist <= batch_size:
        raise ValueError("expected a nonnegative budget and a shortlist within the batch size")
    rng = Random(seed)

    def exact_score(witness):
        value = certify(witness)
        if value is None:
            return None
        if type(value) not in (int, Fraction):
            raise ValueError("certificate scores must be integers or fractions")
        return Fraction(value)

    incumbent, score = initial, exact_score(initial)
    if score is None:
        raise ValueError("the initial witness must pass exact certification")
    shortlisted = accepted = 0
    direction = 1 if maximize else -1
    for start in range(0, budget, batch_size):
        slots = min(batch_size, budget-start)
        batch = [entry for _ in range(slots) if (entry := propose(incumbent, rng)) is not None]
        if not batch:
            continue
        priorities = tuple(estimate(batch))
        if len(priorities) != len(batch) or not all(isfinite(value) for value in priorities):
            raise ValueError("expected one finite proposal priority per witness")
        order = sorted(range(len(batch)), key=lambda i: (-priorities[i], i))
        for index in order[:shortlist]:
            shortlisted += 1
            entry = batch[index]
            value = exact_score(entry)
            if value is not None and direction * value > direction * score:
                incumbent, score = entry, value
                accepted += 1
    return NeighborhoodResult(incumbent, score, budget, shortlisted, accepted)
