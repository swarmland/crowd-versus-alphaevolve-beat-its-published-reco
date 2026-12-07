"""Search for a stronger 150-bin signed witness and print its integer heights."""
import argparse
import sys
from fractions import Fraction
from math import lcm
from pathlib import Path

from verify import convolve, score


def linear_step(heights, radius):
    import numpy as np
    from scipy.optimize import linprog

    size = len(heights)
    convolution = np.convolve(heights, heights)
    # First variation at h is 2 * (h convolved with delta).
    jacobian = np.zeros((2 * size - 1, size))
    for column in range(size):
        jacobian[column:column + size, column] = 2 * heights
    signed = np.vstack((jacobian, -jacobian))
    # The final variable bounds both signs of every linearized coefficient.
    return linprog(
        [0] * size + [1],
        A_ub=np.column_stack((signed, -np.ones(len(signed)))),
        b_ub=np.r_[-convolution, convolution],
        A_eq=[[1] * size + [0]],
        b_eq=[0],
        bounds=[(-radius, radius)] * size + [(0, None)],
        method="highs",
        options={"primal_feasibility_tolerance": 1e-10, "dual_feasibility_tolerance": 1e-10},
    )


def lp_search(source, iterations):
    import numpy as np

    initial = [Fraction(line) for line in source.read_text().splitlines()]
    best = score(initial)
    heights = np.loadtxt(source)
    heights = heights / heights.sum()
    radius = 1e-4
    witness = None
    for _ in range(iterations):
        result = linear_step(heights, radius)
        if not result.success:
            print(f"Stopping search after solver status {result.status}: {result.message}", file=sys.stderr)
            break
        candidate = heights + result.x[:-1]
        integers = [int(round(x * 10**13)) for x in candidate]
        exact = score(integers)
        if exact < best:
            best, witness, heights = exact, integers, candidate
            radius = min(0.001, radius * 1.15)
        else:
            radius *= 0.5
        if radius < 1e-13:
            break
    if witness is None:
        raise SystemExit("no strict improvement found")
    return witness


def exact_search(source, iterations):
    initial = [Fraction(line) for line in source.read_text().splitlines()]
    scale = lcm(*(height.denominator for height in initial))
    heights = [int(height * scale) for height in initial]
    best = score(heights)
    step = max(1, abs(sum(heights)) // 10000)
    for _ in range(iterations):
        coefficients = convolve(heights)
        index = max(range(len(coefficients)), key=lambda k: abs(coefficients[k]))
        sign = 1 if coefficients[index] > 0 else -1
        # Transferring mass from the largest to the smallest signed derivative
        # decreases the current peak to first order. Check all peaks exactly.
        gradient = [sign * heights[index-i] if 0 <= index-i < len(heights) else 0
                    for i in range(len(heights))]
        decrease = max(range(len(heights)), key=gradient.__getitem__)
        increase = min(range(len(heights)), key=gradient.__getitem__)
        candidate = heights.copy()
        candidate[decrease] -= step
        candidate[increase] += step
        achieved = score(candidate)
        if achieved < best:
            heights, best = candidate, achieved
        elif step > 1:
            step //= 2
        else:
            break
    return heights


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--method", choices=("lp", "exact"), default="lp")
    parser.add_argument("--iterations", type=int)
    args = parser.parse_args()
    if args.iterations is not None and args.iterations < 0:
        parser.error("--iterations must be nonnegative")
    source = Path(__file__).with_name("heights.txt")
    if args.method == "exact":
        iterations = args.iterations if args.iterations is not None else 24
        candidate = exact_search(source, iterations)
    else:
        iterations = args.iterations if args.iterations is not None else 160
        candidate = lp_search(source, iterations)
    print(*candidate, sep="\n")
    print(f"exact upper bound = {score(candidate)}", file=sys.stderr)
