from typing import Dict, Optional
from src.ast import Expr, Var, Lambda, Apply


class Environment:
    def __init__(self, parent: Optional['Environment'] = None):
        self.vars: Dict[str, Expr] = {}
        self.parent = parent

    def get(self, name: str) -> Expr:
        if name in self.vars:
            return self.vars[name]
        elif self.parent:
            return self.parent.get(name)
        else:
            raise NameError(f"Undefined variable: {name}")

    def set(self, name: str, value: Expr):
        self.vars[name] = value

    def set_global(self, name: str, value: Expr):
        """Set variable in the global scope"""
        if self.parent:
            self.parent.set_global(name, value)
        else:
            self.set(name, value)

    def update(self, name: str, value: Expr) -> bool:
        """Update existing variable, return True if found"""
        if name in self.vars:
            self.vars[name] = value
            return True
        elif self.parent:
            return self.parent.update(name, value)
        return False

    def child_scope(self) -> 'Environment':
        return Environment(parent=self)


class GlobalEnvironment(Environment):
    def __init__(self):
        super().__init__()
        self.setup_primitives()

    def setup_primitives(self):
        """Setup Church encodings and Y-combinator"""
        # Church true: λt.λf.t
        self.set("true", Lambda("t", Lambda("f", Var("t"))))
        # Church false: λt.λf.f
        self.set("false", Lambda("t", Lambda("f", Var("f"))))

        # Y-combinator for recursion: λf.(λx.f (x x)) (λx.f (x x))
        # Build it step by step to be more explicit
        x1 = Var("x")
        inner_body = Apply(Var("f"), Apply(x1, x1))
        inner_lambda = Lambda("x", inner_body)

        x2 = Var("x")
        inner_body2 = Apply(Var("f"), Apply(x2, x2))
        inner_lambda2 = Lambda("x", inner_body2)

        y_body = Apply(inner_lambda, inner_lambda2)
        y_combinator = Lambda("f", y_body)

        self.set("Y", y_combinator)

        # Church numerals
        self.set("zero", Lambda("f", Lambda("x", Var("x"))))
        self.set("one", Lambda("f", Lambda("x", Apply(Var("f"), Var("x")))))
        self.set("two", Lambda("f", Lambda("x", Apply(Var("f"), Apply(Var("f"), Var("x"))))))