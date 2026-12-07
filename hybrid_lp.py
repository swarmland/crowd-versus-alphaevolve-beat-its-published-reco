"""Optimize affine approximations along a bounded direction."""

from math import isfinite


def maximize_lower_envelope(lines, limit):
    """Maximize level subject to level <= intercept + slope * step.

    The two-variable LP restricts step to [0, limit]. Its lower envelope
    is concave, so an active slope bounds the location of a maximizer.
    Returns a floating-point proposal (step, level) for exact rechecking.
    """
    lines = tuple(lines)
    if not isfinite(limit) or limit < 0 or not lines:
        raise ValueError("need a finite nonnegative step limit and at least one affine line")
    if any(not all(map(isfinite, (intercept, slope, intercept + slope * limit)))
           for intercept, slope in lines):
        raise ValueError("affine endpoints and slopes must be finite")

    lo, hi = 0.0, float(limit)
    for _ in range(60):
        mid = lo + (hi - lo) / 2
        if mid in (lo, hi):
            break
        intercept, slope = min(lines, key=lambda line: line[0] + line[1] * mid)
        if slope > 0:
            lo = mid
        elif slope < 0:
            hi = mid
        else:
            return mid, intercept

    options = [(step, min(a + b * step for a, b in lines))
               for step in (0.0, lo, hi, limit)]
    return max(options, key=lambda result: (result[1], -result[0]))
