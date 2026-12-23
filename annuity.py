"""Can a correct proof leave the question unanswered? Python 3.10+.

Run with python demo.py. No dependencies or network access.
An educational certificate checker for a fixed recurrence over exact scalars.
The algebra, model encoding and induction rule are trusted. A candidate can
supply only the coefficients of a polynomial multiplier in r.
"""

from collections import Counter


def account(rate, periods):
    """One unit at each period end, starting with an empty account."""
    value = 0
    for _ in range(periods):
        value = (1 + rate) * value + 1
    return value


# A polynomial is a dictionary from sorted tuples of symbols to coefficients.
# For instance, {("a", "r"): 2, (): -3} represents 2*a*r - 3.
def add(*polys):
    result = Counter()
    for poly in polys:
        result.update(poly)
    return {key: c for key, c in result.items() if c != 0}


def mul(left, right):
    result = Counter()
    for x, u in left.items():
        for y, v in right.items():
            result[tuple(sorted(x + y))] += u * v
    return add(result)


def sub(left, right):
    return add(left, mul({(): -1}, right))


ONE, ZERO = {(): 1}, {}
R, A, B, N = ({(x,): 1} for x in "rabn")
Q = add(ONE, R)


def residual(a, b):
    """The target equation is r*A_n - B_n + 1 = 0, where B_n = (1+r)^n."""
    return add(sub(mul(R, a), b), ONE)


def multiplier(coefficients):
    """Interpret a short list of ordinary integers, constant term first."""
    if type(coefficients) is not list or not 1 <= len(coefficients) <= 8:
        raise ValueError("Expected 1 to 8 integer coefficients")
    if any(type(c) is not int or abs(c) > 10_000 for c in coefficients):
        raise ValueError("Invalid coefficient")
    return {("r",) * i: c for i, c in enumerate(coefficients) if c}


def check(coefficients):
    """Prove the fixed invariant by induction if both differences vanish."""
    m = multiplier(coefficients)
    base = residual(ZERO, ONE)
    current = residual(A, B)
    following = residual(add(mul(Q, A), ONE), mul(Q, B))
    difference = sub(following, mul(m, current))
    return base == ZERO and difference == ZERO


def check_zero_rate():
    """A separate induction on A_n - n for the specialized recurrence."""
    base = sub(ZERO, ZERO)
    current = sub(A, N)
    following = sub(add(A, ONE), add(N, ONE))
    return base == ZERO and sub(following, current) == ZERO


def stable(rate, periods):
    """Floating-point alternative for rate > -1, moderate inputs."""
    from math import expm1, log1p

    if rate == 0:
        return float(periods)
    return expm1(periods * log1p(rate)) / rate


def search():
    from itertools import product

    return [
        list(pair)
        for pair in product(range(-1, 2), repeat=2)
        if check(list(pair))
    ]
