"""Polish a feasible step on nested rational grids with an exact score oracle."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class PolishedStep:
    step: Fraction
    score: Fraction
    evaluations: int


def polish(
    certify: Callable[[Fraction], Fraction | None],
    lower: int | Fraction,
    upper: int | Fraction,
    *,
    initial: int | Fraction = 0,
    proposals: Sequence[int | Fraction] = (),
    budget: int = 24,
    levels: int = 16,
    maximize: bool,
) -> PolishedStep:
    """Try ordered seeds and bounded dyadic offsets around the best step.

    A callback score of None rejects a trial. Each distinct rational step
    counts once against the budget, including the initial certificate and
    rejected trials. Exact score ties preserve the previous incumbent.
    """
    if not 1 <= budget <= 512 or not 0 <= levels <= 64:
        raise ValueError("budget or refinement level is outside its supported range")
    lo, hi, center = map(Fraction, (lower, upper, initial))
    seeds = tuple(map(Fraction, proposals))
    if not lo <= center <= hi or any(not lo <= value <= hi for value in seeds):
        raise ValueError("initial and proposed steps must be inside the ordered bounds")

    baseline = certify(center)
    if baseline is None:
        raise ValueError("initial step must have an exact certificate score")
    best_step, best_score = center, Fraction(baseline)
    seen = {center}
    sign = 1 if maximize else -1

    def consider(step):
        nonlocal best_step, best_score
        if len(seen) >= budget or step in seen:
            return
        seen.add(step)
        score = certify(step)
        if score is not None and sign * score > sign * best_score:
            best_step, best_score = step, Fraction(score)

    for step in (*seeds, lo, hi):
        consider(step)
        if len(seen) == budget:
            return PolishedStep(best_step, best_score, len(seen))

    radius = (hi - lo) / 2
    for _ in range(levels):
        if not radius or len(seen) >= budget:
            break
        center = best_step
        consider(max(lo, center - radius))
        consider(min(hi, center + radius))
        radius /= 2
    return PolishedStep(best_step, best_score, len(seen))
