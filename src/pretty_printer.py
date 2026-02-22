from src.ast import *


class PrettyPrinter:
    @staticmethod
    def print(expr: Expr, parens: bool = False) -> str:
        if isinstance(expr, Var):
            return expr.name
        elif isinstance(expr, Lambda):
            body_str = PrettyPrinter.print(expr.body)
            return f"λ{expr.param}.{body_str}"
        elif isinstance(expr, Apply):
            func_str = PrettyPrinter.print(expr.func, True)
            arg_str = PrettyPrinter.print(expr.arg, True)
            result = f"{func_str} {arg_str}"
            return f"({result})" if parens else result
        elif isinstance(expr, Number):
            return str(expr.value)
        elif isinstance(expr, Boolean):
            return "true" if expr.value else "false"
        elif isinstance(expr, Add):
            left_str = PrettyPrinter.print(expr.left)
            right_str = PrettyPrinter.print(expr.right)
            return f"({left_str} + {right_str})"
        elif isinstance(expr, Multiply):
            left_str = PrettyPrinter.print(expr.left)
            right_str = PrettyPrinter.print(expr.right)
            return f"({left_str} * {right_str})"
        elif isinstance(expr, If):
            cond_str = PrettyPrinter.print(expr.condition)
            then_str = PrettyPrinter.print(expr.then_branch)
            else_str = PrettyPrinter.print(expr.else_branch)
            return f"(if {cond_str} then {then_str} else {else_str})"
        elif isinstance(expr, Let):
            var_str = expr.var
            value_str = PrettyPrinter.print(expr.value)
            body_str = PrettyPrinter.print(expr.body)
            return f"(let {var_str} = {value_str} in {body_str})"
        elif isinstance(expr, LetRec):
            var_str = expr.var
            value_str = PrettyPrinter.print(expr.value)
            body_str = PrettyPrinter.print(expr.body)
            return f"(let rec {var_str} = {value_str} in {body_str})"
        elif isinstance(expr, Primitive):
            return f"<primitive: {expr.name}>"

        return str(expr)