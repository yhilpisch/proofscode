from logic import (
    proof,
    goal,
    check,
    build,
    script,
    attempt,
    with_assumptions,
    App,
    Arrow,
    check_eq,
    right_zero,
    left_zero,
    Induction,
    CongS,
)
import annuity as bank
from fractions import Fraction


def main():
    # %% Checking composition
    print(check(proof, goal, trace=True))
    for body in ("x", App("g", "p"), App("f", "p")):
        attempt(check, with_assumptions(body), goal)

    # %% Working backwards
    term = build(goal, script, trace=True)
    print(term, term == proof, check(term, goal))
    attempt(check, build(goal, script[:-2] + ["exact p"]), goal)

    # %% Addition recurses on the right. Try reduction before induction.
    attempt(check_eq, "rfl", right_zero)
    attempt(check_eq, "rfl", left_zero)
    print(check_eq(Induction("rfl", CongS("ih")), left_zero, trace=True))

    # %% What have we assumed about the three periods?
    i0, i1, i2 = "I₀", "I₁", "I₂"
    f, g = Arrow(i0, i1), Arrow(i1, i2)
    target = Arrow(f, Arrow(g, Arrow(i0, i2)))
    term = build(target, script)
    print(check(term, target, trace=True))

    # %% Can simulation distinguish 17 from the growth factor?
    rate = Fraction(1, 2)
    q = 1 + rate
    print("A B   F   next F   17 F   q F")
    for a, b in [(0, 1), (4, 2)]:
        current = rate * a - b + 1
        following = rate * (q * a + 1) - q * b + 1
        row = (a, b, current, following, 17 * current, q * current)
        print("{!s} {!s} {!s:>3} {!s:>8} {!s:>6} {!s:>5}".format(*row))
    print(bank.check([17]), bank.check([1, 1]))

    # %% Certificates and the missing case
    for m in ([0], [1], [1, -1], [1, 1]):
        print(m, bank.check(m))
    for a in (12, 999):
        print(a, 0 * a - 1**12 + 1)
    print(bank.check_zero_rate(), bank.account(0, 12))

    # %% Twelve deposits
    r = 1e-16
    t = Fraction(1, 10**16)
    decimal_balance = bank.account(t, 12)
    print(((1 + r) ** 12 - 1) / r, bank.account(r, 12), bank.stable(r, 12))
    print(decimal_balance > 12, float(decimal_balance - 12), float(decimal_balance))

    # %% What if both calculations start with the same stored rate?
    from math import ulp

    stored = Fraction.from_float(r)
    same_input = bank.account(stored, 12)
    print(float(decimal_balance), float(same_input))
    print(float(decimal_balance - same_input))
    print(float((same_input - 12) / Fraction.from_float(ulp(12.0))))

    # %% Searching nine coefficient pairs
    print("Search", bank.search())


if __name__ == "__main__":
    main()
