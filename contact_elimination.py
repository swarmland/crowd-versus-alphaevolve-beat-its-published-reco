"""Exact eliminants and rational enclosures for small polynomial contact systems."""

from dataclasses import dataclass
from fractions import Fraction
from root_isolation import isolate_roots


@dataclass(frozen=True)
class ContactEnclosure:
    coordinates: tuple[tuple[Fraction, Fraction], ...]
    multiplicity: int


@dataclass(frozen=True)
class ContactAnalysis:
    status: str
    eliminant: tuple[Fraction, ...] = ()
    roots: tuple[ContactEnclosure, ...] = ()


def _bounds(polynomial, lower, upper):
    a = b = Fraction(0)
    for coefficient in reversed(polynomial):
        products = (a*lower, a*upper, b*lower, b*upper)
        a, b = min(products)+coefficient, max(products)+coefficient
    return a, b


def coordinate_ranges(shape, bracket):
    """Back-substitute bounded rational functions of the last coordinate."""
    result = []
    for numerator, denominator in shape:
        a, b = _bounds(numerator, *bracket)
        c, d = _bounds(denominator, *bracket)
        if c <= 0 <= d:
            return None
        quotients = (a/c, a/d, b/c, b/d)
        result.append((min(quotients), max(quotients)))
    return tuple(result) + (bracket,)


def inspect_contacts(equations, dimension, lower, upper, *, bits=64, use_sturm=False):
    """Inspect zero-dimensional last-coordinate-bounded systems over the rationals.

    Each input polynomial maps exponent tuples to rational coefficients.
    Only triangular forms with an affine recovery equation for every earlier
    coordinate give proposals. A caller must check the resulting geometry.
    """
    import sympy as sym

    if (dimension not in (2, 3) or bits < 1
            or not isinstance(lower, (int, Fraction))
            or not isinstance(upper, (int, Fraction)) or lower > upper):
        raise ValueError("expected a two- or three-variable system, ordered bounds and positive bits")
    if not equations or len(equations) > 4:
        raise ValueError("expected one to four contact equations")
    for polynomial in equations:
        if any(len(powers) != dimension or any(e < 0 for e in powers) or sum(powers) > 2
               or not isinstance(value, (int, Fraction))
               for powers, value in polynomial.items()):
            raise ValueError("contact equations must be rational and at most quadratic")

    variables = sym.symbols(f"z:{dimension}")
    last = variables[-1]
    exprs = [sym.Poly.from_dict({power: sym.Rational(coefficient.numerator,
                                                     coefficient.denominator)
                                for power, coefficient in equation.items()},
                               *variables, domain=sym.QQ).as_expr()
             for equation in equations]
    basis = sym.groebner(exprs, *variables, domain=sym.QQ, order="lex")
    if list(basis) == [1]:
        return ContactAnalysis("inconsistent")
    if not basis.is_zero_dimensional:
        return ContactAnalysis("positive-dimensional")

    projected = next(poly for poly in basis if poly.free_symbols == {last})
    def exact(value):
        return Fraction(int(value.p), int(value.q))

    def coefficients(expression):
        poly = sym.Poly(expression, last, domain=sym.QQ)
        return tuple(exact(c) for c in reversed(poly.all_coeffs()))

    eliminant = coefficients(projected)
    shape = []
    for axis in variables[:-1]:
        recovery = next((term for term in basis
                         if axis in term.free_symbols and term.free_symbols <= {axis, last}
                         and sym.degree(term, axis) == 1), None)
        if recovery is None:
            return ContactAnalysis("non-triangular", eliminant)
        linear = sym.Poly(recovery, axis)
        shape.append((coefficients(-linear.nth(0)), coefficients(linear.nth(1))))

    def rational(value):
        exact = Fraction(value)
        return sym.Rational(exact.numerator, exact.denominator)

    roots = []
    if use_sturm:
        isolates = (
            ((root.lower, root.upper), root.multiplicity)
            for root in isolate_roots(eliminant, lower, upper, bits=bits)
        )
    else:
        poly = sym.Poly(projected, last, domain=sym.QQ)
        intervals = poly.intervals(
            eps=sym.Rational(1, 1 << bits), inf=rational(lower), sup=rational(upper)
        )
        isolates = (((exact(left), exact(right)), mult) for (left, right), mult in intervals)
    for bracket, mult in isolates:
        ranges = coordinate_ranges(shape, bracket)
        if ranges is None:
            return ContactAnalysis("non-triangular", eliminant)
        roots.append(ContactEnclosure(ranges, mult))
    return ContactAnalysis("isolated", eliminant, tuple(roots))
