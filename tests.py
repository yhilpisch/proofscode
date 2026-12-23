from fractions import Fraction
from itertools import product
from annuity import *

for w in product(range(-2, 3), repeat=4):
    assert check(list(w)) == (w == (1, 1, 0, 0))
for w in ([], [True], [2.0], ["1"], [10001], [1] * 9, {}, None):
    try:
        check(w)
    except ValueError:
        pass
    else:
        raise AssertionError(w)
for r in [
    Fraction(-1),
    Fraction(-1, 4),
    Fraction(0),
    Fraction(1, 10**16),
    Fraction(1, 20),
    Fraction(1),
]:
    for n in range(31):
        a = account(r, n)
        assert a == sum((1 + r) ** k for k in range(n))
        assert r * a == (1 + r) ** n - 1
        if not r:
            assert a == n
assert check_zero_rate()
wrong = residual(mul(Q, add(A, ONE)), mul(Q, B))
assert sub(wrong, mul(Q, residual(A, B))) == mul(R, R)
import logic as l

assert l.check(l.build(l.goal, l.script), l.goal)
for bad in [
    "x",
    None,
    l.Lam("x", 2, "x"),
    l.App(l.Lam("x", "P", "x"), "x"),
    l.with_assumptions(l.App("p", "f")),
    l.with_assumptions(l.App("g", "p")),
    l.with_assumptions(l.App("f", "p")),
    l.build(l.goal, l.script[:-2] + ["exact p"]),
]:
    try:
        l.check(bad, l.goal)
    except l.ProofError:
        pass
    else:
        raise AssertionError(bad)
assert l.check(
    l.Lam("x", "P", l.Lam("x", "Q", "x")), l.Arrow("P", l.Arrow("Q", "Q"))
)
assert not check([17])
stored = Fraction.from_float(1e-16)
exact = account(Fraction(1, 10**16), 12)
control = account(stored, 12)
assert exact > control > 12
assert float(exact) == float(control) > 12
assert search() == [[1, 1]]
assert stable(0, 12) == 12
assert account(Fraction(1, 10**16), 12) > 12
# A checker can reject by returning False or by raising ProofError.
from contextlib import redirect_stdout
from io import StringIO

verdicts = StringIO()
with redirect_stdout(verdicts):
    l.attempt(check, [17])
    l.attempt(check, [1, 1])
    l.attempt(l.check, l.proof, l.goal)
    l.attempt(l.check, "x", l.goal)
assert verdicts.getvalue().splitlines() == [
    "Rejected",
    "Accepted",
    "Accepted",
    "Rejected — Unknown assumption x",
]

print(
    "Passed 625 multipliers, 8 malformed inputs, 186 rational cases, "
    "timing, zero rate and logic checks."
)
