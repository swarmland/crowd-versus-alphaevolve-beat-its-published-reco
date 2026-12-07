"""Optimize regularized affine approximations along a bounded direction."""

from math import isfinite


def maximize_lower_envelope(lines, limit, *, curvature=0.0):
    """Maximize level - curvature * step**2 / 2 over affine upper bounds.

    The bounded LP or QP restricts step to [0, limit]. Its objective is
    concave, so an active model derivative brackets a maximizer.
    Returns a floating-point proposal (step, objective) for exact rechecking.
    """
    lines = tuple(lines)
    if not isfinite(limit) or limit < 0 or not lines:
        raise ValueError("need a finite nonnegative step limit and at least one affine line")
    if any(not all(map(isfinite, (intercept, slope, intercept + slope * limit)))
           for intercept, slope in lines):
        raise ValueError("affine endpoints and slopes must be finite")

    if not isfinite(curvature) or curvature < 0 or not isfinite(curvature * limit * limit):
        raise ValueError("quadratic curvature and bounded penalty must be finite and nonnegative")

    def penalty(step):
        return (curvature * step / 2) * step

    lo, hi = 0.0, float(limit)
    for _ in range(60):
        mid = lo + (hi - lo) / 2
        if mid in (lo, hi):
            break
        intercept, slope = min(lines, key=lambda line: line[0] + line[1] * mid)
        derivative = slope - curvature * mid
        if derivative > 0:
            lo = mid
        elif derivative < 0:
            hi = mid
        else:
            return mid, intercept + slope * mid - penalty(mid)

    options = [(step, min(a + b * step for a, b in lines) - penalty(step))
               for step in (0.0, lo, hi, limit)]
    return max(options, key=lambda result: (result[1], -result[0]))
