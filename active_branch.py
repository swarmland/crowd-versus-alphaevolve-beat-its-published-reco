"""Exact bounded branch-and-bound for local affine-envelope quadratic models."""
from dataclasses import dataclass
from fractions import Fraction
from heapq import heappop, heappush


@dataclass(frozen=True)
class BoundedStep:
    step: Fraction
    value: Fraction
    upper_bound: Fraction
    expanded: int


def line_value(line, step):
    return line[0] + line[1]*step


def interval_upper(lines, left, right, curvature):
    def maximum(line):
        slope = line[1]
        if curvature:
            step = min(right, max(left, slope/curvature))
        else:
            step = right if slope > 0 else left
        return line_value(line, step) - curvature*step**2/2

    return min(map(maximum, lines))


def split_point(lines, left, right, curvature):
    first = min(lines, key=lambda line: line_value(line, left))
    last = min(lines, key=lambda line: line_value(line, right))
    if first[1] != last[1]:
        step = (last[0]-first[0])/(first[1]-last[1])
        if left < step < right:
            return step
    elif curvature:
        step = first[1]/curvature
        if left < step < right:
            return step
    return (left+right)/2


def branch(lines, bound, *, curvature=0, nodes=12, initial=0):
    """Return a feasible trial and a rational upper bound for the local model."""
    lines = [(Fraction(a), Fraction(b)) for a, b in lines]
    bound, curvature, initial = Fraction(bound), Fraction(curvature), Fraction(initial)
    if not lines or min(bound, curvature) < 0 or not 0 <= initial <= bound or nodes < 0:
        raise ValueError("need feasible bounds, nonnegative curvature and a nonnegative node limit")

    def value(step):
        return min(line_value(line, step) for line in lines) - curvature*step**2/2

    best = max(((value(step), -step) for step in (Fraction(0), initial, bound)))
    queue = [(-interval_upper(lines, Fraction(0), bound, curvature), Fraction(0), bound)]
    expanded = 0
    for _ in range(nodes):
        if not queue or -queue[0][0] <= best[0]:
            break
        _, left, right = heappop(queue)
        step = split_point(lines, left, right, curvature)
        best = max(best, (value(step), -step))
        expanded += 1
        for lbound, rbound in ((left, step), (step, right)):
            upper = interval_upper(lines, lbound, rbound, curvature)
            if upper > best[0]:
                heappush(queue, (-upper, lbound, rbound))

    highest = max(best[0], -queue[0][0]) if queue else best[0]
    return BoundedStep(-best[1], best[0], highest, expanded)
