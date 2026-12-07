"""Screen inverse-spectrum signed-convolution proposals in exact arithmetic."""

import argparse
from pathlib import Path
import sys

from finer_grid import PAPER_BOUND, certify, lift, load, packed_score

SCHEDULE = ((7, 0.25, 5), (5, 0.10, 8), (11, 0.50, 3))


def proposals(parent, factor, iterations):
    import numpy as np
    from scipy.optimize import minimize
    from scipy.signal import correlate, fftconvolve
    from scipy.special import logsumexp

    incumbent = lift(parent, factor)
    count = len(incumbent)
    baseline = packed_score(incumbent)
    best = incumbent
    best_score = baseline
    start = np.array(incumbent) * float(count) / sum(incumbent)

    def objective(heights, power):
        mass = heights.sum()
        if mass <= 0 or not np.isfinite(mass):
            return np.inf, np.zeros_like(heights)
        coefficients = fftconvolve(heights, heights)
        magnitudes = np.maximum(np.abs(coefficients), 1e-250)
        logarithms = power * np.log(magnitudes)
        peak = logsumexp(logarithms)
        weights = np.exp(logarithms - peak) * np.sign(coefficients) / magnitudes
        derivative = (
            2 * correlate(weights, heights, mode="valid", method="fft") - 2 / mass
        )
        return peak / power - 2 * np.log(mass), derivative

    for first_power, floor_ratio, cap in SCHEDULE:
        current = start.copy()
        for exponent in range(first_power, 24, 2):
            spectrum = np.abs(np.fft.rfft(current))
            typical = np.median(spectrum[1:])
            if typical <= 0:
                break
            floor = floor_ratio * typical
            weights = np.clip((typical + floor) / (spectrum + floor), 1 / cap, cap)
            weights[0] = 1

            def transform(values, *, inverse=False):
                modes = np.fft.rfft(values)
                return np.fft.irfft(
                    modes / weights if inverse else modes * weights, n=count
                )

            def model(values):
                loss, derivative = objective(transform(values), 1 << exponent)
                return loss, transform(derivative)

            fit = minimize(
                model,
                transform(current, inverse=True),
                jac=True,
                method="L-BFGS-B",
                options={
                    "maxiter": iterations,
                    "ftol": 1e-14,
                    "maxls": 40,
                    "gtol": 1e-11,
                },
            )
            proposal = transform(fit.x)
            if not np.isfinite(proposal).all() or proposal.sum() <= 0:
                break
            current = proposal * count / sum(proposal)
            candidate = [round(value * 10**15) for value in current]
            achieved = packed_score(candidate)
            if achieved < best_score:
                best, best_score = candidate, achieved
        if best != incumbent:
            start = np.array(best) * float(count) / sum(best)
    return best, baseline, best_score


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--factor", type=int, default=1)
    parser.add_argument("--iterations", type=int, default=500)
    args = parser.parse_args()
    if args.factor < 1 or args.iterations < 1:
        parser.error("expected a positive grid factor and iteration limit")
    try:
        parent = load(args.parent)
        exact = certify(parent)
        candidate, baseline, packed = proposals(parent, args.factor, args.iterations)
        if exact != baseline or certify(candidate) != packed:
            raise ValueError(
                "direct verification disagrees with exact proposal screening"
            )
    except (ImportError, OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid witness or proposal setup: {error}\n")
    print(f"Exact improvement over the parent = {baseline-packed}", file=sys.stderr)
    print(
        f"Exact margin below AlphaEvolve's 1.4688 = {PAPER_BOUND-packed}",
        file=sys.stderr,
    )
    print(*candidate, sep="\n")


if __name__ == "__main__":
    main()
