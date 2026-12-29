"""Exact Wigner 6j symbol via the Racah formula.

All angular momenta may be half-integer; internally we work with doubled
(integer) arguments so factorials are exact.
"""
from math import factorial, sqrt
from fractions import Fraction


def _f(x2):
    """factorial of x = x2/2 as Fraction (x2 integer, x >= 0)."""
    assert x2 % 1 == 0
    return Fraction(factorial(x2 // 2))


def _delta2(a2, b2, c2):
    """Delta(abc) = sqrt[(a+b-c)!(a-b+c)!(-a+b+c)!/(a+b+c+1)!] with doubled args."""
    num = _f(a2 + b2 - c2) * _f(a2 - b2 + c2) * _f(-a2 + b2 + c2)
    den = _f(a2 + b2 + c2 + 2)
    return num / den  # Fraction; sqrt taken by caller in float


def _triangle(a2, b2, c2):
    return (a2 + b2 >= c2) and (a2 + c2 >= b2) and (b2 + c2 >= a2) and \
           ((a2 + b2 + c2) % 2 == 0)


def wigner_6j(j1, j2, j3, j4, j5, j6):
    """Wigner 6j {j1 j2 j3; j4 j5 j6}; args may be int or half-integer (as float/Fraction)."""
    vals = [Fraction(v).limit_denominator(10**6) for v in (j1, j2, j3, j4, j5, j6)]
    a = [int(2 * v) for v in vals]  # doubled integers
    if not all([_triangle(a[0], a[1], a[2]), _triangle(a[0], a[4], a[5]),
                _triangle(a[3], a[1], a[5]), _triangle(a[3], a[4], a[2])]):
        return 0.0
    # Racah sum, exact rational arithmetic
    tot = Fraction(0)
    zmin = max(a[0] + a[1] + a[2], a[0] + a[4] + a[5], a[3] + a[1] + a[5], a[3] + a[4] + a[2])
    zmax = min(a[0] + a[1] + a[3] + a[4], a[0] + a[2] + a[3] + a[5], a[1] + a[2] + a[4] + a[5])
    for z2 in range(zmin, zmax + 1, 2):
        num = _f(z2 + 2) * (-1) ** (z2 // 2)
        den = (_f(z2 - a[0] - a[1] - a[2]) * _f(z2 - a[0] - a[4] - a[5]) *
               _f(z2 - a[3] - a[1] - a[5]) * _f(z2 - a[3] - a[4] - a[2]) *
               _f(a[0] + a[1] + a[3] + a[4] - z2) * _f(a[0] + a[2] + a[3] + a[5] - z2) *
               _f(a[1] + a[2] + a[4] + a[5] - z2))
        tot += num / den
    d = (_delta2(a[0], a[1], a[2]) * _delta2(a[0], a[4], a[5]) *
         _delta2(a[3], a[1], a[5]) * _delta2(a[3], a[4], a[2]))
    return float(sqrt(float(d)) * tot)


def c_coupling(F, Fp, Jg, Jm, I):
    """Eq. (1) of arXiv:2605.00959:
    c_{F F'} = (-1)^{F'+Jg+I+1} sqrt((2F+1)(2F'+1)) { Jg Jm 1 ; F' F I }  (zero unless |F-F'|<=1)."""
    if abs(F - Fp) > 1:
        return 0.0
    phase = (-1) ** int(round(Fp + Jg + I + 1))
    return phase * sqrt((2 * F + 1) * (2 * Fp + 1)) * wigner_6j(Jg, Jm, 1, Fp, F, I)


if __name__ == "__main__":
    # cross-check against sympy
    from sympy.physics.wigner import wigner_6j as sp6j
    from sympy import S
    import itertools, random
    random.seed(0)
    maxerr = 0.0
    tests = [(4, 5, 1, 3.5, 2.5, 3.5), (2, 3, 1, 2.5, 1.0, 2.5), (1, 2, 1, 1.5, 0.5, 0.5)]
    for _ in range(200):
        js = [random.choice([S(1)/2, 1, S(3)/2, 2, S(5)/2, 3, S(7)/2, 4, S(9)/2, 5, S(11)/2]) for _ in range(6)]
        tests.append(tuple(js))
    for t in tests:
        mine = wigner_6j(*t)
        try:
            ref = float(sp6j(*t))
        except ValueError:
            ref = 0.0
        maxerr = max(maxerr, abs(mine - ref))
    print("max |mine - sympy| over tests:", maxerr)
    # sanity: 6j with a zero entry: {a b c; d e 0} = delta_ab delta_de (-1)^{a+d+c}/sqrt((2a+1)(2d+1))
    print("check zero:", wigner_6j(4, 5, 1, 5, 4, 0),
          "expected", (-1) ** (4 + 5 + 1) / sqrt(9 * 11))
