"""Fit bounded semidefinite sign moments and draw seeded hyperplane proposals."""

from collections.abc import Sequence
from dataclasses import dataclass
from math import fsum, hypot, isfinite
from random import Random

MAX_DIMENSION = 64
MAX_RANK = 16
MAX_SWEEPS = 64
MAX_ROUNDS = 256


@dataclass(frozen=True)
class Moment:
    vectors: tuple[tuple[float, ...], ...]
    initial_objective: float
    objective: float

    def gram(self) -> tuple[tuple[float, ...], ...]:
        return tuple(tuple(_dot(left, right) for right in self.vectors)
                     for left in self.vectors)


def _dot(left, right):
    return fsum(x * y for x, y in zip(left, right, strict=True))


def _unit(vector):
    norm = hypot(*vector)
    return tuple(value / norm for value in vector) if norm else None


def _weights(matrix):
    n = len(matrix)
    if not 1 <= n <= MAX_DIMENSION or any(len(row) != n for row in matrix):
        raise ValueError("expected a square objective matrix within the dimension cap")
    rows = tuple(tuple(map(float, row)) for row in matrix)
    if any(not isfinite(value) for row in rows for value in row):
        raise ValueError("objective entries must be finite")
    if any(rows[i][j] != rows[j][i] for i in range(n) for j in range(i)):
        raise ValueError("objective matrix must be symmetric")
    scale = max((abs(rows[i][j]) for i in range(n) for j in range(i)), default=0) or 1
    return tuple(tuple(value / scale if i != j else 0.0 for j, value in enumerate(row))
                 for i, row in enumerate(rows))


def fit(
    matrix: Sequence[Sequence[float]], *, seed: int, rank: int = 3, sweeps: int = 8,
) -> Moment:
    """Fit a feasible moment for a diagonal-one symmetric SDP.

    Unit rows V keep the moment V V^T positive semidefinite. Each coordinate
    update aligns one row with its weighted field, maximizing the objective
    with the other rows fixed. Reporting uses the normalized off-diagonal
    objective, whose diagonal is constant on the feasible set. This
    low-rank local solve supplies hypotheses for exact downstream checking.
    """
    if not 1 <= rank <= MAX_RANK or not 0 <= sweeps <= MAX_SWEEPS:
        raise ValueError("rank and sweeps must respect their respective caps")
    weights = _weights(matrix)
    n = len(weights)
    rng = Random(seed)
    basis = (1.0,) + (0.0,) * (rank - 1)
    vectors = [_unit(tuple(rng.gauss(0, 1) for _ in range(rank))) or basis
               for _ in range(n)]

    def objective():
        return 2 * fsum(weights[i][j] * _dot(vectors[i], vectors[j])
                         for i in range(n) for j in range(i))

    initial = objective()
    indices = list(range(n))
    for _ in range(sweeps):
        rng.shuffle(indices)
        for i in indices:
            field = tuple(fsum(weight * vector[k] for weight, vector in
                               zip(weights[i], vectors, strict=True))
                          for k in range(rank))
            direction = _unit(field)
            if direction is not None:
                vectors[i] = direction
    return Moment(tuple(vectors), initial, objective())


def rounded_signs(moment: Moment, *, seed: int, rounds: int) -> tuple[tuple[int, ...], ...]:
    """Sample independent hyperplanes in factor space and return their signs."""
    if not 0 <= rounds <= MAX_ROUNDS:
        raise ValueError("round count exceeds its supported range")
    rank = len(moment.vectors[0])
    rng = Random(seed)
    signs = []
    for _ in range(rounds):
        normal = tuple(rng.gauss(0, 1) for _ in range(rank))
        signs.append(tuple(1 if _dot(vector, normal) >= 0 else -1
                           for vector in moment.vectors))
    return tuple(signs)
