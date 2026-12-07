"""Explore angular-slack cells and enclose contact events for insertion rays."""

import argparse
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from pathlib import Path
import sys

from check_candidate import read_vectors, squared_norm, validate_angles
from seeded_search import certify_trial, dot

sys.path.append(str(Path(__file__).resolve().parents[2]))
from interval_newton import enclose_root
from map_elites import search as map_elites


@dataclass(frozen=True)
class State:
    vectors: tuple[tuple[int, ...], ...]
    ray: tuple[int, ...]
    squared_cosine: Fraction


def worst_contact(ray, existing):
    norm = squared_norm(ray)
    if not norm:
        raise ValueError("zero ray cannot be scored")

    def cosine(entry):
        point, point_norm = entry
        return Fraction(max(0, dot(ray, point))**2, norm * point_norm)

    worst = max(existing, key=cosine)
    return worst[0], cosine(worst)


def polish_ray(ray, contact):
    """Move toward the contact's orthogonal plane and bracket angular equality."""
    contact_norm = squared_norm(contact)
    initial_dot = dot(ray, contact)
    if initial_dot <= 0 or 4 * initial_dot**2 <= contact_norm * squared_norm(ray):
        return ray, None
    step = tuple(Fraction(-initial_dot * x, contact_norm) for x in contact)
    orthogonal = tuple(x + dx for x, dx in zip(ray, step))
    if not any(orthogonal):
        return ray, None

    # Along this ray the contact dot product is nonnegative for 0 <= t <= 1.
    # The polynomial is 4*dot(t)^2 - ||ray(t)||^2*||contact||^2.
    polynomial = (
        4 * initial_dot**2 - contact_norm * squared_norm(ray),
        -8 * initial_dot**2 - 2 * contact_norm * dot(ray, step),
        4 * initial_dot**2 - contact_norm * squared_norm(step),
    )
    bracket = enclose_root(polynomial, 0, 1, steps=8, bits=28)
    t = bracket.upper + (1 - bracket.upper) / 32
    return tuple(x + t * dx for x, dx in zip(ray, step)), bracket


def search(parent, seed, budget):
    first = tuple(parent)
    validate_angles(first)
    if not budget:
        return parent
    dimension = len(first[0])

    @cache
    def existing(vectors):
        return tuple((point, squared_norm(point)) for point in vectors)

    @cache
    def exact_count(vectors):
        validate_angles(vectors)
        return len(vectors)

    def describe(state):
        extent = max(map(abs, state.ray))
        support = sum(2 * abs(value) >= extent for value in state.ray)
        return int(state.squared_cosine * 16), support

    def propose(state, rng):
        anchor = state.ray if rng.randrange(2) else (0,) * dimension
        perturbation = tuple(x + rng.randint(-1024, 1024) for x in anchor)
        ray = perturbation if any(perturbation) else state.ray
        blockers = existing(state.vectors)
        contact, squared_cosine = worst_contact(ray, blockers)
        polished, _ = polish_ray(ray, contact)
        extent = max(map(abs, polished))
        direction = tuple(Fraction(value, extent) for value in polished)
        added = certify_trial(direction, blockers, scale=10**13)
        candidate = state.vectors + (added,) if added is not None else state.vectors
        return State(candidate, ray, squared_cosine)

    def certify(state):
        try:
            # Exact fractional slack guides selection within a fixed count.
            return Fraction(exact_count(state.vectors)) + (1 - state.squared_cosine) / 8
        except ValueError:
            return None

    axis = (1024,) + (0,) * (dimension - 1)
    initial = State(first, axis, worst_contact(axis, existing(first))[1])
    elites = map_elites(initial, describe=describe, propose=propose, certify=certify,
                       seed=seed, budget=budget, maximize=True, pool_size=4)
    champion = max(elites, key=lambda elite: elite.score).candidate.vectors
    return list(champion) if len(champion) > len(parent) else parent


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
        result = search(parent, args.seed, args.budget)
        validate_angles(result)
    except (OSError, ValueError) as error:
        parser.exit(1, f"invalid kissing witness: {error}\n")
    print(f"Exact direction count {len(result)} versus CMA parent {len(parent)}.", file=sys.stderr)
    for row in result:
        print(*row)
