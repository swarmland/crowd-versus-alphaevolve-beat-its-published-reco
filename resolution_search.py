"""Carry an exact incumbent through a bounded coarse-to-fine search."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import Generic, TypeVar

Witness = TypeVar("Witness")


@dataclass(frozen=True)
class Level:
    scale: Fraction
    proposals: int
    accepted: int
    score: Fraction


@dataclass(frozen=True)
class Continuation(Generic[Witness]):
    witness: Witness
    score: Fraction
    levels: tuple[Level, ...]


def run_levels(
    initial: Witness,
    scales: Sequence[int | Fraction],
    *,
    budget: int,
    propose: Callable[[Witness, Fraction], Witness | None],
    certify: Callable[[Witness], int | Fraction | None],
    maximize: bool,
) -> Continuation[Witness]:
    """Run strict exact acceptance over descending positive resolution scales.

    Each proposal receives the current incumbent and the active scale.
    The last levels receive any remainder after dividing the budget
    evenly. Failed or infeasible proposals count against the budget.
    Callbacks should leave their input states intact and use None to
    signal failure or rejection.
    """
    exact_scales = tuple(map(Fraction, scales))
    if (not exact_scales or budget < 0 or exact_scales[-1] <= 0
            or any(left <= right for left, right in zip(exact_scales, exact_scales[1:]))):
        raise ValueError("expected descending positive scales and a nonnegative budget")

    initial_score = certify(initial)
    if initial_score is None:
        raise ValueError("initial witness must be certified")
    incumbent, score = initial, Fraction(initial_score)
    direction = 1 if maximize else -1
    regular, remainder = divmod(budget, len(exact_scales))
    totals = []

    for i, scale in enumerate(exact_scales):
        allocated = regular + (i >= len(exact_scales) - remainder)
        accepted = 0
        for _ in range(allocated):
            candidate = propose(incumbent, scale)
            if candidate is None:
                continue
            achieved = certify(candidate)
            if achieved is not None and direction * achieved > direction * score:
                incumbent, score = candidate, Fraction(achieved)
                accepted += 1
        totals.append(Level(scale, allocated, accepted, score))

    return Continuation(incumbent, score, tuple(totals))
