"""Bounded diagonal covariance adaptation for mirrored trial proposals."""
from dataclasses import dataclass
from itertools import islice
from math import exp, hypot, isfinite, log, sqrt
from random import Random


@dataclass(frozen=True)
class SearchResult:
    point: tuple
    value: object
    evaluations: int
    sigma: float
    variance: tuple


def mirrored(mean, scales, rng):
    while True:
        offset = tuple(rng.gauss(0, scale) for scale in scales)
        for sign in (1, -1):
            yield tuple(center + sign*delta for center, delta in zip(mean, offset))


def minimize(objective, mean, sigma, budget, seed):
    """Minimize a rankable objective, counting the initial mean in the budget."""
    mean = tuple(map(float, mean))
    sigma = float(sigma)
    dimension = len(mean)
    if (not dimension or not all(map(isfinite, mean)) or not isfinite(sigma) or sigma <= 0
            or type(budget) is not int or budget < 1):
        raise ValueError("need a finite nonempty mean, positive finite scale and positive integer budget")

    size = 4 + int(3*log(dimension))
    population = size + size % 2
    parents = population // 2
    weights = [log(parents + 0.5) - log(rank) for rank in range(1, parents+1)]
    weight_sum = sum(weights)
    weights = [weight/weight_sum for weight in weights]
    effective = 1 / sum(weight**2 for weight in weights)
    cc = (4 + effective/dimension) / (dimension+4+2*effective/dimension)
    cs = (effective+2) / (dimension+effective+5)
    c1 = 2 / ((dimension+1.3)**2+effective)
    cmu = min(1-c1, 2*(effective-2+1/effective)/((dimension+2)**2+effective))
    damping = 1 + 2*max(0, sqrt((effective-1)/(dimension+1))-1) + cs
    chi = sqrt(dimension) * (1-1/(4*dimension)+1/(21*dimension**2))

    rng = Random(seed)
    variance = [1.0] * dimension
    path_sigma = [0.0] * dimension
    path_covariance = [0.0] * dimension
    point, value = mean, objective(mean)
    for generation, start in enumerate(range(1, budget, population), 1):
        scales = [sigma*sqrt(v) for v in variance]
        trials = islice(mirrored(mean, scales, rng), min(population, budget-start))
        ordered = sorted(((objective(trial), trial) for trial in trials), key=lambda item: item[0])
        if ordered[0][0] < value:
            value, point = ordered[0]
        if len(ordered) < population:
            break

        steps = [tuple((x-center)/sigma for x, center in zip(trial, mean))
                 for _, trial in ordered[:parents]]
        shift = [sum(weight*step for weight, step in zip(weights, axis)) for axis in zip(*steps)]
        mean = tuple(center+sigma*step for center, step in zip(mean, shift))

        rate_sigma = sqrt(cs*(2-cs)*effective)
        path_sigma = [(1-cs)*path + rate_sigma*step/sqrt(var)
                      for path, step, var in zip(path_sigma, shift, variance)]
        path_length = hypot(*path_sigma)
        expected = sqrt(1-(1-cs)**(2*generation))*chi
        active = path_length < (1.4+2/(dimension+1))*expected
        rate_covariance = sqrt(cc*(2-cc)*effective) if active else 0.0
        path_covariance = [(1-cc)*path + rate_covariance*step
                           for path, step in zip(path_covariance, shift)]
        old_weight = 1-c1-cmu + (0 if active else c1*cc*(2-cc))
        ranked_variance = [sum(weight*step**2 for weight, step in zip(weights, axis))
                           for axis in zip(*steps)]
        variance = [max(1e-24, old_weight*var + c1*path**2 + cmu*ranked_var)
                    for var, path, ranked_var in zip(variance, path_covariance, ranked_variance)]
        sigma = max(1e-150, min(1e150, sigma*exp(cs/damping*(path_length/chi-1))))

    return SearchResult(point, value, budget, sigma, tuple(variance))
