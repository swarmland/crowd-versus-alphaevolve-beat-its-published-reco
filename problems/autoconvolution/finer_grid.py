"""Search and certify signed step functions on refined equal-width grids."""

import argparse
from fractions import Fraction
from pathlib import Path
import sys

from compare import PUBLISHED_SCORE
from verify import integer_heights, score
from verify_fine_certificate import byte_coefficients

FOLDER = Path(__file__).resolve().parent
ROOT = FOLDER.parents[1]
PAPER_BOUND = Fraction("1.4688")
POWERS = (64, 256, 1024, 4096, 16384, 65536, 262144)
HEIGHT_GRID = 10**15


def load(path):
    values = [Fraction(line) for line in path.read_text().splitlines()]
    if not values:
        raise ValueError("expected at least one step height")
    return integer_heights(values)


def lift(heights, factor):
    """Refine the grid while representing the same step function."""
    if factor < 1:
        raise ValueError("refinement factor must be positive")
    return [height for height in heights for _ in range(factor)]


def certify(heights):
    exact = score(heights)
    if packed_score(heights) != exact:
        raise ValueError("direct and signed-radix objectives disagree")
    return exact


def compare(parent, result):
    if len(result) <= len(parent) or len(result) % len(parent):
        raise ValueError("the candidate must refine the parent grid by an integer factor")
    factor = len(result) // len(parent)
    reference = certify(parent)
    lifted = certify(lift(parent, factor))
    if lifted != reference:
        raise ValueError("refining the unchanged step function changed its objective")
    return reference, certify(result)


def packed_score(heights):
    mass = sum(heights)
    if not mass:
        raise ValueError("zero integral")
    return Fraction(2 * len(heights) * max(map(abs, byte_coefficients(heights))), mass**2)


def search(parent, factor, seed, restarts, iterations, *, fft=False, powers=POWERS):
    """Propose smoother peak profiles, retaining only exact improvements."""
    import numpy as np
    from scipy.optimize import minimize
    from scipy.special import logsumexp
    from scipy.signal import correlate, fftconvolve

    start = lift(parent, factor)
    size = len(start)
    exact = packed_score(start)
    baseline = np.asarray(start, dtype=np.float64) * size / sum(start)
    rng = np.random.default_rng(seed)
    best = start

    def objective(x, power):
        mass = x.sum()
        if mass <= 0:
            return np.inf, np.zeros_like(x)
        convolution = fftconvolve(x, x) if fft else np.convolve(x, x)
        magnitude = np.maximum(np.abs(convolution), 1e-250)
        logs = power * np.log(magnitude)
        normalizer = logsumexp(logs)
        weights = np.exp(logs - normalizer) * np.sign(convolution) / magnitude
        variation = (correlate(weights, x, mode="valid", method="fft") if fft
                     else np.correlate(weights, x, mode="valid"))
        gradient = 2 * variation - 2 / mass
        return normalizer / power - 2 * np.log(mass), gradient

    for restart in range(restarts):
        current = baseline.copy()
        if restart:
            # Change the new subcell degrees of freedom while keeping every
            # old bin's average, up to proposal precision.
            contrast = rng.standard_normal((len(parent), factor))
            contrast -= contrast.mean(axis=1)[:, None]
            current += contrast.ravel() * (0.005 if restart == 1 else 0.03)
        for power in powers:
            proposal = minimize(objective, current, args=(power,), jac=True, method="L-BFGS-B",
                                options={"maxiter": iterations, "ftol": 1e-14,
                                         "maxls": 40, "gtol": 1e-11})
            mass = sum(proposal.x)
            if not np.all(np.isfinite(proposal.x)) or mass <= 0:
                break
            current = proposal.x * size / mass
            trial = [round(value * HEIGHT_GRID) for value in current]
            achieved = packed_score(trial)
            if achieved < exact:
                best, exact = trial, achieved
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, default=ROOT / "runs/milp/autoconvolution-best.txt")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--candidate", type=Path)
    mode.add_argument("--search", action="store_true")
    parser.add_argument("--factor", type=int, default=2)
    parser.add_argument("--seed", type=int, default=3)
    parser.add_argument("--restarts", type=int, default=3)
    parser.add_argument("--iterations", type=int, default=500)
    parser.add_argument("--powers", type=int, nargs="+", default=POWERS,
                        help="Increasing positive objective smoothing exponents.")
    parser.add_argument("--fft", action="store_true", help="Use FFT proposal arithmetic during search.")
    args = parser.parse_args()
    if args.factor < 2 or args.restarts < 1 or args.iterations < 1:
        parser.error("factor must be at least two and search budgets must be positive")

    if args.powers[0] < 1 or any(a >= b for a, b in zip(args.powers, args.powers[1:])):
        parser.error("smoothing exponents must be increasing positive integers")

    try:
        parent = load(args.parent)
        if args.search:
            result = search(parent, args.factor, args.seed, args.restarts, args.iterations,
                            fft=args.fft, powers=args.powers)
        else:
            result = load(args.candidate)
        old, new = compare(parent, result)
        source = certify(load(FOLDER / "heights.txt"))
        if source != PUBLISHED_SCORE:
            raise ValueError("the companion source witness failed exact recertification")
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid fine-grid comparison: {error}\n")

    records = [
        f"{len(parent)} to {len(result)} bins",
        f"Exact C3 = {new}",
        f"Exact margin below the published 1.4688 bound = {PAPER_BOUND - new}",
        f"Exact margin below the companion witness = {source - new}",
        f"Exact margin below the internal parent = {old - new}",
    ]
    print(*records, sep="\n", file=sys.stderr if args.search else sys.stdout)
    if args.search:
        print(*result, sep="\n")


if __name__ == "__main__":
    main()
