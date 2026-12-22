"""Safe declarative rule evaluator (Section 5). No eval(). Operators: eq, in, and, or, not."""
from typing import Any


def eval_expr(expr: dict[str, Any] | None, ctx: dict[str, Any]) -> bool:
    if not expr:
        return True
    if "and" in expr:
        return all(eval_expr(sub, ctx) for sub in expr["and"])
    if "or" in expr:
        return any(eval_expr(sub, ctx) for sub in expr["or"])
    if "not" in expr:
        return not eval_expr(expr["not"], ctx)
    if "eq" in expr:
        field, expected = expr["eq"]
        return ctx.get(field) == expected
    if "in" in expr:
        field, allowed = expr["in"]
        val = ctx.get(field)
        if isinstance(val, list):
            return any(v in allowed for v in val)
        return val in allowed
    # shorthand {field: value_or_list} -> eq / in
    for field, expected in expr.items():
        val = ctx.get(field)
        if isinstance(expected, list):
            if isinstance(val, list):
                if not any(v in expected for v in val):
                    return False
            elif val not in expected:
                return False
        elif val != expected:
            return False
    return True
