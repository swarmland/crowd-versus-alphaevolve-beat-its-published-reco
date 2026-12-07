"""Solve bounded one-hot choices of affine contact models exactly."""

from dataclasses import dataclass
from fractions import Fraction

Rational = int | Fraction
Line = tuple[Rational, Rational]


@dataclass(frozen=True)
class Ray:
    """A continuous step bound and affine lower-margin model for one choice."""

    limit: Rational
    rows: tuple[Line, ...]


@dataclass(frozen=True)
class ActiveChoice:
    ray: int
    step: Fraction
    margin: Fraction
    binding: tuple[int, ...]


def _active_segments(rows: tuple[Line, ...]):
    """Build the rational lower envelope in decreasing-slope order."""
    levels = {}
    for intercept, slope in rows:
        intercept, slope = Fraction(intercept), Fraction(slope)
        levels[slope] = min(levels.get(slope, intercept), intercept)

    segments = []
    for slope, intercept in sorted(levels.items(), reverse=True):
        while segments:
            old_slope, old_intercept, old_start = segments[-1]
            start = (intercept - old_intercept) / (old_slope - slope)
            if old_start is None or start > old_start:
                break
            segments.pop()
        else:
            start = None
        segments.append((slope, intercept, start))
    return segments


def _maximize_ray(ray: Ray) -> tuple[Fraction, Fraction]:
    bound = Fraction(ray.limit)
    segments = _active_segments(ray.rows)
    best = max(
        (min(Fraction(a) + Fraction(b)*step for a, b in ray.rows), -step)
        for step in (Fraction(0), bound)
    )
    for slope, intercept, start in segments[1:]:
        if 0 < start < bound:
            best = max(best, (intercept + slope * start, -start))
    return best[0], -best[1]


def select(rays: tuple[Ray, ...], *, max_rays: int = 8, max_rows: int = 64) -> ActiveChoice:
    """Maximize a one-hot MILP by fixing each of its bounded discrete choices.

    With exactly one ray selected, its continuous step lies in [0, limit]
    and the objective is bounded above by every selected affine row.
    Fixing the ray's binary variable reduces the subproblem to a 1D LP.
    Ties favor the earliest ray and, within it, the smallest step.
    """
    if not 1 <= len(rays) <= max_rays:
        raise ValueError("expected a nonempty ray list within the ray cap")
    if any(ray.limit < 0 or not 1 <= len(ray.rows) <= max_rows for ray in rays):
        raise ValueError("expected nonnegative limits and nonempty rows within the row cap")

    solutions = [_maximize_ray(ray) for ray in rays]
    index = max(range(len(rays)), key=lambda i: solutions[i][0])
    value, step = solutions[index]
    binding = tuple(i for i, (a, b) in enumerate(rays[index].rows)
                    if Fraction(a) + Fraction(b)*step == value)
    return ActiveChoice(index, step, value, binding)
