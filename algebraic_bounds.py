"""Exact comparisons and rational bounds for quadratic radicals."""

from fractions import Fraction
from math import isqrt

Rational = int | Fraction


def _sign(value: Rational) -> int:
    return int(value > 0) - int(value < 0)


def surd_sign(a: Rational, b: Rational, radicand: Rational = 2) -> int:
    """Return the exact sign of a + b*sqrt(radicand)."""
    a, b, radicand = map(Fraction, (a, b, radicand))
    if radicand < 0:
        raise ValueError("the radicand must be nonnegative")
    if not b or not radicand:
        return _sign(a)
    if not a or _sign(a) == _sign(b):
        return _sign(b)
    return _sign(a) * _sign(a*a - radicand*b*b)


def sqrt_lower(value: Rational, grid: int) -> Fraction:
    """Return the largest multiple of 1/grid at or below the square root."""
    value = Fraction(value)
    if value < 0 or grid <= 0:
        raise ValueError("the radicand must be nonnegative and the grid positive")
    scaled = value * grid**2
    floor = isqrt(scaled.numerator // scaled.denominator)
    return Fraction(floor, grid)


def sqrt_enclosure(value: Rational, grid: int) -> tuple[Fraction, Fraction]:
    """Bound a square root by adjacent rational grid endpoints."""
    lower = sqrt_lower(value, grid)
    upper = lower if lower**2 == value else lower + Fraction(1, grid)
    return lower, upper
