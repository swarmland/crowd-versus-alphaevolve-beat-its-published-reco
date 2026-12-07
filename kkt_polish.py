"""Solve bounded rational affine-envelope QPs and verify their KKT conditions."""
from fractions import Fraction


def lower_envelope(lines):
    intercepts = {}
    for intercept, slope in lines:
        intercepts[slope] = min(intercept, intercepts.get(slope, intercept))

    envelope = []
    for slope, intercept in sorted(intercepts.items(), reverse=True):
        start = None
        while envelope:
            previous_start, a, b = envelope[-1]
            start = (intercept - a) / (b - slope)
            if previous_start is None or start > previous_start:
                break
            envelope.pop()
        envelope.append((start, intercept, slope))
    return envelope


def satisfies_kkt(lines, bound, curvature, step, objective):
    if not 0 <= step <= bound:
        return False
    affine = [a + b*step for a, b in lines]
    level = min(affine)
    if objective != level - curvature*step**2/2:
        return False
    if bound == 0:
        return True

    derivative = [b - curvature*step for (_, b), value in zip(lines, affine) if value == level]
    if step == 0:
        return min(derivative) <= 0
    if step == bound:
        return max(derivative) >= 0
    return min(derivative) <= 0 <= max(derivative)


def solve(lines, bound, *, curvature=0):
    """Return exact (step, objective) for a bounded regularized lower envelope."""
    lines = [(Fraction(a), Fraction(b)) for a, b in lines]
    bound, curvature = Fraction(bound), Fraction(curvature)
    if not lines or min(bound, curvature) < 0:
        raise ValueError("need a nonempty envelope, nonnegative bound and nonnegative curvature")

    envelope = lower_envelope(lines)
    candidates = []
    for index, (start, intercept, slope) in enumerate(envelope):
        lower = max(Fraction(0), start) if start is not None else Fraction(0)
        end = envelope[index + 1][0] if index + 1 < len(envelope) else bound
        upper = min(bound, end)
        if lower > upper:
            continue
        if curvature:
            step = min(upper, max(lower, slope / curvature))
        else:
            step = upper if slope > 0 else lower
        candidates.append((step, intercept + slope*step - curvature*step**2/2))

    step, objective = max(candidates, key=lambda pair: (pair[1], -pair[0]))
    if not satisfies_kkt(lines, bound, curvature, step, objective):
        raise ArithmeticError("rational solution fails active-slope KKT certificate")
    return step, objective
