# Use absolute imports
from src.ast import *
from src.environment import Environment, GlobalEnvironment
from typing import Set


class Substitution:
    @staticmethod
    def free_variables(expr: Expr) -> Set[str]:
        if isinstance(expr, Var):
            return {expr.name}
        elif isinstance(expr, Lambda):
            return Substitution.free_variables(expr.body) - {expr.param}
        elif isinstance(expr, Apply):
            return Substitution.free_variables(expr.func) | Substitution.free_variables(expr.arg)
        elif isinstance(expr, (Number, Boolean)):
            return set()
        elif isinstance(expr, (Add, Multiply)):
            return Substitution.free_variables(expr.left) | Substitution.free_variables(expr.right)
        elif isinstance(expr, If):
            return (Substitution.free_variables(expr.condition) |
                    Substitution.free_variables(expr.then_branch) |
                    Substitution.free_variables(expr.else_branch))
        elif isinstance(expr, Let):
            return Substitution.free_variables(expr.value) | (Substitution.free_variables(expr.body) - {expr.var})
        elif isinstance(expr, LetRec):
            return (Substitution.free_variables(expr.value) - {expr.var}) | (
                        Substitution.free_variables(expr.body) - {expr.var})
        return set()

    @staticmethod
    def alpha_convert(expr: Lambda, new_param: str) -> Lambda:
        if new_param == expr.param:
            return expr

        def replace(e: Expr, old: str, new: str) -> Expr:
            if isinstance(e, Var):
                return Var(new) if e.name == old else e
            elif isinstance(e, Lambda):
                if e.param == old:
                    return e
                return Lambda(e.param, replace(e.body, old, new))
            elif isinstance(e, Apply):
                return Apply(replace(e.func, old, new), replace(e.arg, old, new))
            elif isinstance(e, (Number, Boolean)):
                return e
            elif isinstance(e, (Add, Multiply)):
                return type(e)(replace(e.left, old, new), replace(e.right, old, new))
            elif isinstance(e, If):
                return If(
                    replace(e.condition, old, new),
                    replace(e.then_branch, old, new),
                    replace(e.else_branch, old, new)
                )
            elif isinstance(e, Let):
                if e.var == old:
                    return e
                return Let(e.var, replace(e.value, old, new), replace(e.body, old, new))
            elif isinstance(e, LetRec):
                if e.var == old:
                    return e
                return LetRec(e.var, replace(e.value, old, new), replace(e.body, old, new))
            return e

        new_body = replace(expr.body, expr.param, new_param)
        return Lambda(new_param, new_body)

    @staticmethod
    def substitute(expr: Expr, var: str, replacement: Expr) -> Expr:
        if isinstance(expr, Var):
            return replacement if expr.name == var else expr

        elif isinstance(expr, Lambda):
            if expr.param == var:
                return expr

            if expr.param in Substitution.free_variables(replacement):
                new_param = Substitution.fresh_name(
                    expr.param,
                    Substitution.free_variables(expr.body) | Substitution.free_variables(replacement)
                )
                expr = Substitution.alpha_convert(expr, new_param)

            return Lambda(expr.param, Substitution.substitute(expr.body, var, replacement))

        elif isinstance(expr, Apply):
            return Apply(
                Substitution.substitute(expr.func, var, replacement),
                Substitution.substitute(expr.arg, var, replacement)
            )

        elif isinstance(expr, (Number, Boolean)):
            return expr

        elif isinstance(expr, (Add, Multiply)):
            return type(expr)(
                Substitution.substitute(expr.left, var, replacement),
                Substitution.substitute(expr.right, var, replacement)
            )

        elif isinstance(expr, If):
            return If(
                Substitution.substitute(expr.condition, var, replacement),
                Substitution.substitute(expr.then_branch, var, replacement),
                Substitution.substitute(expr.else_branch, var, replacement)
            )

        elif isinstance(expr, Let):
            if expr.var == var:
                return Let(expr.var, Substitution.substitute(expr.value, var, replacement), expr.body)
            else:
                if expr.var in Substitution.free_variables(replacement):
                    new_var = Substitution.fresh_name(
                        expr.var,
                        {var} | Substitution.free_variables(expr.value) |
                        Substitution.free_variables(expr.body) | Substitution.free_variables(replacement)
                    )
                    new_body = Substitution.substitute(expr.body, expr.var, Var(new_var))
                    return Let(
                        new_var,
                        Substitution.substitute(expr.value, var, replacement),
                        Substitution.substitute(new_body, var, replacement)
                    )
                else:
                    return Let(
                        expr.var,
                        Substitution.substitute(expr.value, var, replacement),
                        Substitution.substitute(expr.body, var, replacement)
                    )

        elif isinstance(expr, LetRec):
            if expr.var == var:
                return expr
            else:
                if expr.var in Substitution.free_variables(replacement):
                    new_var = Substitution.fresh_name(
                        expr.var,
                        {var} | Substitution.free_variables(expr.value) |
                        Substitution.free_variables(expr.body) | Substitution.free_variables(replacement)
                    )
                    new_value = Substitution.substitute(expr.value, expr.var, Var(new_var))
                    new_body = Substitution.substitute(expr.body, expr.var, Var(new_var))
                    return LetRec(
                        new_var,
                        Substitution.substitute(new_value, var, replacement),
                        Substitution.substitute(new_body, var, replacement)
                    )
                else:
                    return LetRec(
                        expr.var,
                        Substitution.substitute(expr.value, var, replacement),
                        Substitution.substitute(expr.body, var, replacement)
                    )

        return expr

    @staticmethod
    def fresh_name(base: str, used: Set[str]) -> str:
        if base not in used:
            return base
        i = 1
        while f"{base}_{i}" in used:
            i += 1
        return f"{base}_{i}"


class EvaluationStrategy:
    def eval(self, expr: Expr, env: Environment) -> Expr:
        raise NotImplementedError


class CallByValue(EvaluationStrategy):
    def eval(self, expr: Expr, env: Environment) -> Expr:
        if isinstance(expr, Var):
            return env.get(expr.name)

        elif isinstance(expr, Lambda):
            return Lambda(expr.param, expr.body)

        elif isinstance(expr, Apply):
            func = self.eval(expr.func, env)
            arg = self.eval(expr.arg, env)

            if isinstance(func, Lambda):
                new_body = Substitution.substitute(func.body, func.param, arg)
                return self.eval(new_body, env)
            return Apply(func, arg)

        elif isinstance(expr, Number):
            return expr

        elif isinstance(expr, Boolean):
            return expr

        elif isinstance(expr, Add):
            left = self.eval(expr.left, env)
            right = self.eval(expr.right, env)

            if isinstance(left, Number) and isinstance(right, Number):
                return Number(left.value + right.value)
            raise TypeError("Addition requires numbers")

        elif isinstance(expr, Multiply):
            left = self.eval(expr.left, env)
            right = self.eval(expr.right, env)

            if isinstance(left, Number) and isinstance(right, Number):
                return Number(left.value * right.value)
            raise TypeError("Multiplication requires numbers")

        elif isinstance(expr, If):
            cond = self.eval(expr.condition, env)

            if isinstance(cond, Boolean):
                branch = expr.then_branch if cond.value else expr.else_branch
                return self.eval(branch, env)
            elif isinstance(cond, Lambda):
                then_val = self.eval(expr.then_branch, env)
                else_val = self.eval(expr.else_branch, env)
                result = Apply(Apply(cond, then_val), else_val)
                return self.eval(result, env)
            raise TypeError("Condition must be boolean")

        elif isinstance(expr, Let):
            value = self.eval(expr.value, env)
            new_env = env.child_scope()
            new_env.set(expr.var, value)
            return self.eval(expr.body, new_env)

        elif isinstance(expr, LetRec):
            # Create temporary environment for recursion
            temp_env = env.child_scope()
            temp_env.set(expr.var, expr.value)  # Not evaluated yet

            # Evaluate the value in the temporary environment
            value = self.eval(expr.value, temp_env)

            # Update the value in environment
            env.set(expr.var, value)

            return self.eval(expr.body, env)

        return expr


class CallByName(EvaluationStrategy):
    def eval(self, expr: Expr, env: Environment) -> Expr:
        if isinstance(expr, Var):
            val = env.get(expr.name)
            # Don't evaluate further in call-by-name for variables
            return val

        elif isinstance(expr, Lambda):
            return Lambda(expr.param, expr.body)

        elif isinstance(expr, Apply):
            func = self.eval(expr.func, env)

            if isinstance(func, Lambda):
                # Substitute unevaluated argument
                new_body = Substitution.substitute(func.body, func.param, expr.arg)
                return self.eval(new_body, env)
            return Apply(func, expr.arg)

        elif isinstance(expr, (Number, Boolean)):
            return expr

        elif isinstance(expr, (Add, Multiply)):
            left = self.eval(expr.left, env)
            right = self.eval(expr.right, env)

            if isinstance(expr, Add) and isinstance(left, Number) and isinstance(right, Number):
                return Number(left.value + right.value)
            elif isinstance(expr, Multiply) and isinstance(left, Number) and isinstance(right, Number):
                return Number(left.value * right.value)
            raise TypeError("Arithmetic operations require numbers")

        elif isinstance(expr, If):
            cond = self.eval(expr.condition, env)

            if isinstance(cond, Boolean):
                branch = expr.then_branch if cond.value else expr.else_branch
                return self.eval(branch, env)
            elif isinstance(cond, Lambda):
                then_val = expr.then_branch
                else_val = expr.else_branch
                result = Apply(Apply(cond, then_val), else_val)
                return self.eval(result, env)
            raise TypeError("Condition must be boolean")

        elif isinstance(expr, Let):
            # Substitute without evaluating
            new_body = Substitution.substitute(expr.body, expr.var, expr.value)
            return self.eval(new_body, env)

        elif isinstance(expr, LetRec):
            # Create temporary environment for recursion
            temp_env = env.child_scope()
            temp_env.set(expr.var, expr.value)  # Not evaluated yet

            # Evaluate the value in the temporary environment
            value = self.eval(expr.value, temp_env)

            # Update the value in environment
            env.set(expr.var, value)

            return self.eval(expr.body, env)

        return expr


class Interpreter:
    def __init__(self, strategy: str = 'call_by_value'):
        self.environment = GlobalEnvironment()
        self.strategy = self._create_strategy(strategy)

    def _create_strategy(self, strategy_name: str) -> EvaluationStrategy:
        strategies = {
            'call_by_value': CallByValue,
            'call_by_name': CallByName,
        }
        if strategy_name not in strategies:
            raise ValueError(f"Unknown strategy: {strategy_name}")
        return strategies[strategy_name]()

    def evaluate(self, expr: Expr) -> Expr:
        return self.strategy.eval(expr, self.environment)

    def change_strategy(self, strategy: str):
        self.strategy = self._create_strategy(strategy)