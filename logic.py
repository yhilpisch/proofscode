def compose(f, g, p):
    return g(f(p))


from dataclasses import dataclass


@dataclass(frozen=True)
class Arrow:
    domain: "str | Arrow"
    codomain: "str | Arrow"

    def __str__(self):
        left = (
            f"({self.domain})"
            if isinstance(self.domain, Arrow)
            else self.domain
        )
        return f"{left} → {self.codomain}"


@dataclass(frozen=True)
class Lam:
    name: str
    domain: str | Arrow
    body: "str | Lam | App"

    def __str__(self):
        return f"λ{self.name}. {self.body}"


@dataclass(frozen=True)
class App:
    fn: "str | Lam | App"
    arg: "str | Lam | App"

    def __str__(self):
        fn = f"({self.fn})" if isinstance(self.fn, Lam) else self.fn
        return f"{fn}({self.arg})"


P, Q, R = "P", "Q", "R"
goal = Arrow(Arrow(P, Q), Arrow(Arrow(Q, R), Arrow(P, R)))


def with_assumptions(body):
    return Lam("f", Arrow(P, Q), Lam("g", Arrow(Q, R), Lam("p", P, body)))


proof = with_assumptions(App("g", App("f", "p")))


class ProofError(ValueError):
    pass


def is_prop(t):
    return type(t) is str or (
        type(t) is Arrow and is_prop(t.domain) and is_prop(t.codomain)
    )


def infer(term, ctx, trace=False):
    match term:
        case str(name):
            if name not in ctx:
                raise ProofError(f"Unknown assumption {name}")
            result = ctx[name]
        case Lam(str(name), domain, body) if is_prop(domain):
            local = {**ctx, name: domain}
            result = Arrow(domain, infer(body, local, trace))
        case App(fn, arg):
            rule = infer(fn, ctx, trace)
            if not isinstance(rule, Arrow):
                raise ProofError(f"{fn} has type {rule} and cannot be applied")
            actual = infer(arg, ctx, trace)
            if actual != rule.domain:
                raise ProofError(f"{term} needs {rule.domain}, got {actual}")
            result = rule.codomain
        case _:
            raise ProofError("Malformed proof term")
    if trace:
        print(f"  {str(term):24} : {result}")
    return result


def check(term, target, trace=False):
    if not is_prop(target):
        raise ProofError("Malformed proposition")
    actual = infer(term, {}, trace)
    if actual != target:
        raise ProofError(f"Proved {actual}, expected {target}")
    return True


def attempt(checker, *args):
    try:
        accepted = checker(*args)
    except ProofError as error:
        print("Rejected —", error)
    else:
        print("Accepted" if accepted is True else "Rejected")


def build(target, script, trace=False):
    ctx, wrappers = {}, []
    for line in script:
        action, name = line.split()
        if trace:
            print(f"Need {str(target):32}  {line}")
        if action == "intro" and isinstance(target, Arrow) and name not in ctx:
            ctx[name] = target.domain
            wrappers.append(("lambda", name))
            target = target.codomain
        elif action == "apply" and isinstance(ctx.get(name), Arrow):
            rule = ctx[name]
            if rule.codomain != target:
                raise ProofError(f"{name} cannot produce {target}")
            wrappers.append(("call", name))
            target = rule.domain
        elif action == "exact":
            term = name
            for kind, x in reversed(wrappers):
                term = (
                    Lam(x, ctx[x], term) if kind == "lambda" else App(x, term)
                )
            return term
        else:
            raise ProofError(f"Cannot use {line}")
    raise ProofError(f"Unsolved goal {target}")


script = ["intro f", "intro g", "intro p", "apply g", "apply f", "exact p"]


@dataclass(frozen=True)
class S:
    value: "int | str | S | Add"

    def __str__(self):
        return f"S({self.value})"


@dataclass(frozen=True)
class Add:
    left: "int | str | S | Add"
    right: "int | str | S | Add"

    def __str__(self):
        return f"({self.left} + {self.right})"


n = "n"


def reduce_nat(expr, at=n):
    """Replace the symbol n with at, then compute wherever the rules allow."""
    match expr:
        case int() if type(expr) is int and expr == 0:
            return 0
        case "n":
            return at
        case S(x):
            return S(reduce_nat(x, at))
        case Add(x, y):
            a, b = reduce_nat(x, at), reduce_nat(y, at)
            if b == 0:
                return a
            if isinstance(b, S):
                return S(reduce_nat(Add(a, b.value)))
            return Add(a, b)
        case _:
            raise ProofError("Invalid natural number expression")


@dataclass(frozen=True)
class CongS:
    proof: object


@dataclass(frozen=True)
class Induction:
    base: object
    step: object


def instance(equation, at):
    left, right = equation
    return reduce_nat(left, at), reduce_nat(right, at)


def check_eq(proof, equation, trace=False):
    def verify(term, goal, ih=None):
        a, b = goal
        if trace:
            print(f"  {str(a) + ' = ' + str(b):24}  using {term}")
        match term:
            case "rfl" if a == b:
                return True
            case "ih" if ih is None:
                raise ProofError("No induction hypothesis is available here")
            case "ih" if goal == ih:
                return True
            case CongS(inner) if isinstance(a, S) and isinstance(b, S):
                return verify(inner, (a.value, b.value), ih)
            case _:
                raise ProofError(f"{term} does not prove {a} = {b}")

    if isinstance(proof, Induction):
        verify(proof.base, instance(equation, 0))
        return verify(
            proof.step, instance(equation, S(n)), instance(equation, n)
        )
    return verify(proof, instance(equation, n))


right_zero = (Add(n, 0), n)
left_zero = (Add(0, n), n)
