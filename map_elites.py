"""Bounded MAP-Elites with surrogate-ranked proposals and exact admission."""

import random
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from typing import Generic, TypeVar

Candidate = TypeVar("Candidate")
Cell = tuple[int, ...]


@dataclass(frozen=True)
class Elite(Generic[Candidate]):
    cell: Cell
    candidate: Candidate
    score: Fraction


def _predict(cell: Cell, archive: dict[Cell, Elite[Candidate]]) -> Fraction:
    """Average three nearest certified cell scores with inverse-distance weights."""
    distances = sorted(
        (sum(abs(x - y) for x, y in zip(cell, other, strict=True)), other)
        for other in archive
    )
    neighbors = [(Fraction(1, 1 + distance), archive[other].score)
                 for distance, other in distances[:3]]
    return sum(weight * score for weight, score in neighbors) / sum(
        weight for weight, _ in neighbors
    )


def search(
    initial: Candidate,
    *,
    describe: Callable[[Candidate], Cell],
    propose: Callable[[Candidate, random.Random], Candidate],
    certify: Callable[[Candidate], Fraction | None],
    seed: int,
    budget: int,
    maximize: bool,
    pool_size: int = 8,
    explore_every: int = 4,
) -> tuple[Elite[Candidate], ...]:
    """Return one exact-score elite per occupied cell, ordered by cell.

    The caller bins its behavior features into fixed-dimension integer tuples.
    The initial certificate counts against the budget. Each remaining slot
    generates a bounded pool and certifies one candidate. At regular intervals
    an untried cell gets priority, with generation order breaking ties. The
    surrogate ranks the other pools. None denotes a rejected certificate.
    Proposal and descriptor callbacks should leave their input states intact.
    """
    if budget < 1 or pool_size < 1 or explore_every < 1:
        raise ValueError("budget, pool size and exploration period must be positive")

    rng = random.Random(seed)
    initial_cell = describe(initial)
    score = certify(initial)
    if score is None:
        raise ValueError("initial candidate must have an exact certificate")
    archive = {initial_cell: Elite(initial_cell, initial, score)}
    tried_cells = {initial_cell}
    direction = 1 if maximize else -1

    for slot in range(budget - 1):
        occupied = tuple(sorted(archive))
        pool = []
        for _ in range(pool_size):
            candidate = propose(archive[rng.choice(occupied)].candidate, rng)
            pool.append((describe(candidate), candidate))

        if slot % explore_every == 0:
            cell, candidate = min(pool, key=lambda entry: entry[0] in tried_cells)
        else:
            cell, candidate = max(
                pool, key=lambda entry: direction * _predict(entry[0], archive)
            )
        tried_cells.add(cell)
        score = certify(candidate)
        if score is None:
            continue
        previous = archive.get(cell)
        if previous is None or direction * score > direction * previous.score:
            archive[cell] = Elite(cell, candidate, score)

    return tuple(archive[cell] for cell in sorted(archive))
