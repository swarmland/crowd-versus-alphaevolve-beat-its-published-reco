"""Round small repair models that favor mean improvement and penalize disagreement."""

from math import fsum

from sdp_moments import fit, rounded_signs


def contact_signs(gradients, rng, *, rounds=6):
    rows = tuple(tuple(map(float, row)) for row in gradients)
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("expected a nonempty rectangular set of contact gradients")
    dimension = len(rows[0])
    scale = max(abs(value) for row in rows for value in row) or 1
    rows = tuple(tuple(value / scale for value in row) for row in rows)
    center = tuple(fsum(column) / len(rows) for column in zip(*rows, strict=True))
    residuals = tuple(tuple(value - mean for value, mean in zip(row, center, strict=True))
                      for row in rows)
    matrix = [[0.0] * (dimension + 1) for _ in range(dimension + 1)]
    for i, mean in enumerate(center, start=1):
        matrix[0][i] = matrix[i][0] = mean
        for j in range(1, i):
            disagreement = fsum(row[i - 1] * row[j - 1] for row in residuals) / len(rows)
            matrix[i][j] = matrix[j][i] = -disagreement / 2
    moment = fit(matrix, seed=rng.getrandbits(64), rank=3, sweeps=6)
    signs = rounded_signs(moment, seed=rng.getrandbits(64), rounds=rounds)
    # The anchor represents the linear component of the binary objective.
    return tuple(dict.fromkeys(tuple(row[0] * value for value in row[1:]) for row in signs))
