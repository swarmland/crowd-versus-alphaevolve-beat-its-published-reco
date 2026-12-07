"""Eliminate rational disk tangencies and recover certified root brackets."""

from fractions import Fraction

from algebraic_bounds import sqrt_enclosure
from root_isolation import isolate_roots

ROOT_GRID = 10**52


def support_difference(base, other):
    """Subtract two squared tangencies to produce a linear equation."""
    x, y, radius = base
    u, v, neighbor_radius = other
    constant = Fraction(u*u+v*v-neighbor_radius**2 - (x*x+y*y-radius**2)) / 2
    return u-x, v-y, neighbor_radius-radius, constant


def _affine_center(first, second):
    a, b, c, d = map(Fraction, first)
    e, f, g, h = map(Fraction, second)
    determinant = a*f-b*e
    if not determinant:
        return None

    def solve(rhs_first, rhs_second):
        return ((rhs_first*f-b*rhs_second) / determinant,
                (a*rhs_second-rhs_first*e) / determinant)
    return solve(d, h), solve(-c, -g)


def _radii(polynomial):
    constant, linear, quadratic = polynomial
    if not quadratic:
        if linear:
            radius = -constant / linear
            return ((radius, radius),)
        return ()
    discriminant = linear*linear - 4*quadratic*constant
    if discriminant < 0:
        return ()
    lower, upper = sqrt_enclosure(discriminant, ROOT_GRID)
    return tuple(tuple(sorted(((-linear+direction*lower)/(2*quadratic),
                               (-linear+direction*upper)/(2*quadratic))))
                 for direction in (-1, 1))


def tangencies(anchor, first, second, *, isolate=False):
    """Give exact radius enclosures and nearby rational centers.

    The two linear equations eliminate x and y. The monic triangular
    equations for x, y and the remaining radius polynomial form a
    lexicographic basis when the radius polynomial is nonconstant.
    """
    model = _affine_center(first, second)
    if model is None:
        return ()
    (x0, y0), (xr, yr) = model
    ux, vy, radius = anchor
    dx, dy = x0-ux, y0-vy
    polynomial = (dx*dx+dy*dy-radius*radius,
                  2*(dx*xr+dy*yr-radius),
                  xr*xr+yr*yr-1)
    brackets = _radii(polynomial)
    if isolate:
        # Quadratic formula bounds seed Sturm subdivision with at most
        # one distinct root on each side of the vertex.
        brackets = tuple(dict.fromkeys(
            (root.lower, root.upper)
            for lower, upper in brackets
            for root in isolate_roots(polynomial, lower, upper, bits=140)
        ))
    result = []
    for lower, upper in brackets:
        if upper <= 0:
            continue
        midpoint = (lower+upper)/2
        result.append(((x0+xr*midpoint, y0+yr*midpoint), (lower, upper)))
    return tuple(result)


def three_disks(anchors, *, isolate=False):
    anchor, first, second = anchors
    return tangencies(anchor, support_difference(anchor, first),
                      support_difference(anchor, second), isolate=isolate)
