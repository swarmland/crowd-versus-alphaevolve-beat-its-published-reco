"""Enclose polynomial roots with exact rational interval Newton and bisection."""

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from math import ceil, floor


@dataclass(frozen=True)
class RootBracket:
    lower: Fraction
    upper: Fraction
    newton_steps: int
    bisections: int


def _value(coefficients: Sequence[Fraction], x: Fraction) -> Fraction:
    result = Fraction(0)
    for coefficient in reversed(coefficients):
        result = result * x + coefficient
    return result


def _range(
    coefficients: Sequence[Fraction], lower: Fraction, upper: Fraction
) -> tuple[Fraction, Fraction]:
    lo = hi = Fraction(0)
    for coefficient in reversed(coefficients):
        endpoints = (lo * lower, lo * upper, hi * lower, hi * upper)
        lo = min(endpoints) + coefficient
        hi = max(endpoints) + coefficient
    return lo, hi


def enclose_root(
    coefficients: Sequence[int | Fraction],
    lower: int | Fraction,
    upper: int | Fraction,
    *,
    steps: int = 12,
    bits: int = 48,
) -> RootBracket:
    """Enclose a root using ascending polynomial coefficients and exact inputs.

    The endpoints must have opposite signs or contain an endpoint root. The
    iteration intersects the Newton image with the bracket when the derivative
    excludes zero. Outward dyadic rounding bounds growth in endpoint
    denominators. Exact bisection supplies a contraction when the Newton image
    is unusable. The returned bracket encloses at least one root, even when the
    work limit is reached. This routine makes no claim about other roots.
    """
    if steps < 0 or bits < 1 or not coefficients:
        raise ValueError("expected coefficients, nonnegative steps and positive bits")

    polynomial = tuple(map(Fraction, coefficients))
    lo, hi = Fraction(lower), Fraction(upper)
    if lo > hi:
        raise ValueError("expected ordered endpoints")

    f_lo, f_hi = _value(polynomial, lo), _value(polynomial, hi)
    if not f_lo:
        return RootBracket(lo, lo, 0, 0)
    if not f_hi:
        return RootBracket(hi, hi, 0, 0)
    if (f_lo < 0) == (f_hi < 0):
        raise ValueError("expected a sign-changing bracket or endpoint root")

    derivative = tuple(index * coefficient for index, coefficient in
                       enumerate(polynomial[1:], start=1))
    grid = 1 << bits
    newton_steps = bisections = 0

    for _ in range(steps):
        width = hi - lo
        if width * grid <= 1:
            break
        middle = (lo + hi) / 2
        f_middle = _value(polynomial, middle)
        if not f_middle:
            return RootBracket(middle, middle, newton_steps, bisections)

        slope_lo, slope_hi = _range(derivative, lo, hi)
        if slope_lo > 0 or slope_hi < 0:
            image = (middle - f_middle / slope_lo, middle - f_middle / slope_hi)
            new_lo = max(lo, Fraction(floor(min(image) * grid), grid))
            new_hi = min(hi, Fraction(ceil(max(image) * grid), grid))
            if new_hi - new_lo <= 3 * width / 4:
                lo, hi = new_lo, new_hi
                newton_steps += 1
                continue

        f_lo = _value(polynomial, lo)
        if not f_lo:
            return RootBracket(lo, lo, newton_steps, bisections)
        if (f_lo < 0) == (f_middle < 0):
            lo = middle
        else:
            hi = middle
        bisections += 1

    return RootBracket(lo, hi, newton_steps, bisections)
