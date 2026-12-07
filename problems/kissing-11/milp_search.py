"""Select angular insertion rays with exact MILP and contact continuation."""

import argparse
from fractions import Fraction
from pathlib import Path
from random import Random
import sys

from check_candidate import read_vectors, squared_norm, validate_angles
from seeded_search import certify_trial, dot

sys.path.append(str(Path(__file__).resolve().parents[2]))
from active_milp import Ray, select
from contact_homotopy import track_contact


def angular_polynomial(ray, direction, contact, norm):
    start = dot(ray, contact)
    change = dot(direction, contact)
    return (squared_norm(ray) - 4 * Fraction(start**2, norm),
            2 * dot(ray, direction) - 8 * Fraction(start * change, norm),
            squared_norm(direction) - 4 * Fraction(change**2, norm))


def select_ray(ray, incumbent):
    dots = [(dot(ray, point), point, norm) for point, norm in incumbent]
    contacts = sorted((entry for entry in dots if entry[0] > 0),
                      key=lambda entry: Fraction(entry[0]**2, entry[2]),
                      reverse=True)[:8]
    directions = []
    for product, point, norm in contacts[:4]:
        direction = tuple(Fraction(-product * value, norm) for value in point)
        if any(base + change for base, change in zip(ray, direction, strict=True)):
            directions.append(direction)
    if not directions:
        return ()

    models = [tuple(angular_polynomial(ray, direction, contact, norm)
                    for _, contact, norm in contacts) for direction in directions]
    choice = select(tuple(Ray(1, tuple(poly[:2] for poly in polynomials))
                          for polynomials in models))
    direction = directions[choice.ray]
    steps = [choice.step]
    for index in choice.binding:
        polynomial = models[choice.ray][index]
        constant, slope, _ = polynomial
        if not slope or not 0 <= -constant/slope <= 1:
            continue
        corrected = track_contact(polynomial, 0, 1, stages=9)
        if corrected.parameter == 1:
            steps.extend((corrected.step, min(1, corrected.step + Fraction(1, 10**8))))
    return tuple(tuple(base + step * change for base, change in
                       zip(ray, direction, strict=True)) for step in steps)


def search(parent, seed, budget):
    validate_angles(parent)
    rng = Random(seed)
    result = list(parent)
    incumbent = [(point, squared_norm(point)) for point in parent]
    dimension = len(parent[0])
    for _ in range(budget):
        ray = tuple(rng.randint(-1024, 1024) for _ in range(dimension))
        if not any(ray):
            continue
        for proposal in (ray, *select_ray(ray, incumbent)):
            extent = max(map(abs, proposal))
            if not extent:
                continue
            unit_box = tuple(Fraction(value, extent) for value in proposal)
            trial = certify_trial(unit_box, incumbent, scale=10**13)
            if trial is not None:
                result.append(trial)
                incumbent.append((trial, squared_norm(trial)))
                break
    return result if len(result) > len(parent) else parent


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    try:
        parent = read_vectors(args.parent)
        candidate = search(parent, args.seed, args.budget)
        validate_angles(candidate)
    except (OSError, ValueError) as error:
        parser.exit(1, f"invalid kissing witness: {error}\n")
    print(f"Exact count {len(candidate)} versus MAP-Elites parent {len(parent)}.",
          file=sys.stderr)
    for point in candidate:
        print(*point)
