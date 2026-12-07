"""Count and isolate real polynomial roots with exact rational Sturm sequences."""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class IsolatedRoot:
    lower: Fraction
    upper: Fraction
    multiplicity: int


def _trim(polynomial):
    end = len(polynomial)
    while end and polynomial[end - 1] == 0:
        end -= 1
    return tuple(polynomial[:end])


def _derivative(polynomial):
    return tuple(i * coefficient for i, coefficient in enumerate(polynomial[1:], 1))


def _value(polynomial, at):
    result = Fraction(0)
    for coefficient in reversed(polynomial):
        result = result * at + coefficient
    return result


def _divide(numerator, denominator):
    remainder = list(numerator)
    quotient = [Fraction(0)] * max(0, len(numerator) - len(denominator) + 1)
    while len(remainder) >= len(denominator):
        offset = len(remainder) - len(denominator)
        factor = remainder[-1] / denominator[-1]
        quotient[offset] = factor
        for index, term in enumerate(denominator, start=offset):
            remainder[index] -= factor * term
        while remainder and remainder[-1] == 0:
            remainder.pop()
    return _trim(quotient), tuple(remainder)


def _gcd(left, right):
    while right:
        left, right = right, _divide(left, right)[1]
    return tuple(term / left[-1] for term in left)


def _square_free(polynomial):
    repeated = _gcd(polynomial, _derivative(polynomial))
    return _divide(polynomial, repeated)[0], repeated


def _sturm(polynomial):
    chain = [polynomial, _derivative(polynomial)]
    while chain[-1]:
        remainder = _divide(chain[-2], chain[-1])[1]
        chain.append(tuple(-term for term in remainder))
    return tuple(chain[:-1])


def _variations(sequence, at):
    signs = [number > 0 for poly in sequence if (number := _value(poly, at))]
    return sum(left != right for left, right in zip(signs, signs[1:]))


def isolate_roots(coefficients, lower, upper, *, bits=48, node_limit=4096):
    """Return ordered closed enclosures with disjoint interiors for all roots."""
    inputs = (*coefficients, lower, upper)
    if (
        not all(isinstance(i, (int, Fraction)) for i in inputs)
        or upper < lower
        or bits < 1
        or node_limit < 1
    ):
        raise ValueError(
            "expected exact rational coefficients and bounds and positive work limits"
        )
    polynomial = _trim(tuple(map(Fraction, inputs[:-2])))
    if not polynomial:
        raise ValueError("the zero polynomial has infinitely many roots")
    if len(polynomial) == 1:
        return ()
    lower, upper = Fraction(lower), Fraction(upper)
    distinct, repeated = _square_free(polynomial)
    sequence = _sturm(distinct)
    multiplicity_sequences = []
    while len(repeated) > 1:
        polynomial, repeated = _square_free(repeated)
        multiplicity_sequences.append((polynomial, _sturm(polynomial)))

    def multiplicity(a, b):
        if a == b:
            return 1 + sum(_value(poly, a) == 0 for poly, _ in multiplicity_sequences)
        return 1 + sum(
            _variations(chain, a) > _variations(chain, b)
            for _, chain in multiplicity_sequences
        )

    brackets = []
    if _value(distinct, lower) == 0:
        brackets.append(IsolatedRoot(lower, lower, multiplicity(lower, lower)))
    # Ignoring zeros in V(t) uses its right-hand value at a root. A
    # variation drop counts roots in (a, b], so handle the lower endpoint
    # separately and keep that convention throughout subdivision.
    pending = [
        (lower, upper, _variations(sequence, lower), _variations(sequence, upper))
    ]
    nodes = 0
    while pending:
        a, b, left, right = pending.pop()
        if left == right:
            continue
        nodes += 1
        if nodes > node_limit:
            raise ValueError("root isolation exceeded its exact subdivision budget")
        if left - right == 1:
            if _value(distinct, b) == 0:
                brackets.append(IsolatedRoot(b, b, multiplicity(b, b)))
                continue
            if (b - a) * (1 << bits) <= 1 and _value(distinct, a) != 0:
                brackets.append(IsolatedRoot(a, b, multiplicity(a, b)))
                continue
        mid = (a + b) / 2
        middle = _variations(sequence, mid)
        pending.extend(((mid, b, middle, right), (a, mid, left, middle)))
    return tuple(brackets)
