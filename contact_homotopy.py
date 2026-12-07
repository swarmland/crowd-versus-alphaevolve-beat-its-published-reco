"""Bounded rational predictor-corrector continuation of contact polynomials."""

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Continuation:
    step: Fraction
    parameter: Fraction
    residual: Fraction
    attempts: int
    corrections: int


def _model(coefficients, weight, x):
    value = derivative = Fraction(0)
    for i in reversed(range(len(coefficients))):
        derivative = derivative * x + value
        term = coefficients[i] if i < 2 else weight * coefficients[i]
        value = value * x + term
    return value, derivative


def track_contact(
    coefficients: Sequence[int | Fraction],
    lower: int | Fraction,
    upper: int | Fraction,
    *,
    stages: int = 16,
    corrections: int = 6,
    bits: int = 128,
) -> Continuation:
    """Track the affine root as higher powers enter the contact equation.

    The starting affine root must lie inside [lower, upper]. The stage cap
    counts attempted advances of the homotopy parameter. Each attempt uses at
    most the given number of Newton moves, each with at most four damped
    trials. The residual is absolute and refers to the final polynomial.
    A parameter below one reports incomplete continuation. Even at one,
    the finite residual is a proposal diagnostic and needs exact rechecking.
    """
    if len(coefficients) < 2 or stages < 0 or corrections < 0 or bits < 16:
        raise ValueError("expected a nonconstant model, nonnegative budgets and at least 16 bits")

    polynomial = tuple(map(Fraction, coefficients))
    constant, slope = polynomial[:2]
    if not slope:
        raise ValueError("the affine model needs a nonzero slope")
    lo, hi = Fraction(lower), Fraction(upper)
    position = -constant / slope
    if not lo <= position <= hi:
        raise ValueError("the affine root must start inside the ordered contact bounds")

    grid = 1 << bits
    tolerance = max(map(abs, polynomial)) * Fraction(16, grid)

    def bounded(value):
        return max(lo, min(hi, Fraction(round(value * grid), grid)))

    def correct(point, target):
        for used in range(corrections + 1):
            value, derivative = _model(polynomial, target, point)
            if abs(value) <= tolerance:
                return point, used
            if not derivative or used == corrections:
                break
            move = value / derivative
            for damping in (1, 2, 4, 8):
                trial = bounded(point - move / damping)
                trial_value, _ = _model(polynomial, target, trial)
                if abs(trial_value) < abs(value):
                    point = trial
                    break
            else:
                return None, used + 1
        return None, used

    parameter, step = Fraction(0), Fraction(1, 4)
    attempts = total_corrections = 0
    for _ in range(stages):
        if parameter == 1:
            break
        target = min(Fraction(1), parameter + step)
        full, _ = _model(polynomial, Fraction(1), position)
        nonlinear = full - constant - slope * position
        _, derivative = _model(polynomial, parameter, position)
        attempts += 1
        if not derivative:
            break
        predictor = position - (target - parameter) * nonlinear / derivative
        candidate, used = correct(bounded(predictor), target)
        total_corrections += used
        if candidate is None:
            step /= 2
            continue
        position, parameter = candidate, target
        step *= 2

    residual = abs(_model(polynomial, Fraction(1), position)[0])
    return Continuation(position, parameter, residual, attempts, total_corrections)


def continue_intersection(left, right) -> Fraction | None:
    """Continue an interior affine intersection between two polynomial rays."""
    difference = tuple(Fraction(a) - b for a, b in zip(left, right, strict=True))
    constant, slope = difference[:2]
    if slope and 0 < -constant / slope < 1:
        contact = track_contact(difference, 0, 1, stages=8)
        if contact.parameter == 1:
            return contact.step
    return None
