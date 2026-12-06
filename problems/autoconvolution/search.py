"""Search for a stronger 150-bin signed witness and print its integer heights."""
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from verify import score


def linear_step(heights, radius):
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


def search(source):
    initial = [Fraction(line) for line in source.read_text().splitlines()]
    best = score(initial)
    heights = np.loadtxt(source)
    heights = heights / heights.sum()
    radius = 1e-4
    witness = None
    for _ in range(160):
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
    print(f"exact upper bound = {best}", file=sys.stderr)
    return witness


if __name__ == "__main__":
    print(*search(Path(__file__).with_name("heights.txt")), sep="\n")
