"""Exact symbolic math with SymPy — the brain explains, SymPy guarantees the answer."""
import re
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor

TRANS = standard_transformations + (implicit_multiplication_application, convert_xor)
LOCALS = {"e": sp.E, "pi": sp.pi, "i": sp.I, "inf": sp.oo, "oo": sp.oo}
BLOCK = re.compile(r"__|import|lambda|exec|eval|open|os\.|sys\.|subprocess|;|getattr|globals")
OPS = ["solve", "simplify", "diff", "integrate", "limit", "factor", "expand", "series", "evaluate", "matrix_inverse", "eigen"]


def _p(s: str):
    if BLOCK.search(s):
        raise ValueError("Unsafe expression")
    s = s.replace("^", "**")
    if "=" in s and "==" not in s:
        l, r = s.split("=", 1)
        return sp.Eq(parse_expr(l, LOCALS, transformations=TRANS), parse_expr(r, LOCALS, transformations=TRANS))
    return parse_expr(s, LOCALS, transformations=TRANS)


def solve_math(expression: str, operation: str = "simplify", variable: str = "x",
               lower: str = "", upper: str = "", point: str = "0", order: int = 1) -> dict:
    try:
        v = sp.Symbol(variable)
        if operation in ("matrix_inverse", "eigen"):
            M = sp.Matrix(sp.sympify(expression))
            res = M.inv() if operation == "matrix_inverse" else {str(k): m for k, m in M.eigenvals().items()}
        else:
            e = _p(expression)
            if operation == "solve":
                if isinstance(e, sp.Eq) or not hasattr(e, "free_symbols") or v in e.free_symbols:
                    res = sp.solve(e, v)
                else:
                    res = sp.solve(e)
            elif operation == "diff":
                res = sp.diff(e, v, int(order))
            elif operation == "integrate":
                res = sp.integrate(e, (v, _p(lower), _p(upper))) if lower and upper else sp.integrate(e, v)
            elif operation == "limit":
                res = sp.limit(e, v, _p(point))
            elif operation == "series":
                res = sp.series(e, v, _p(point), int(order) + 5)
            elif operation == "evaluate":
                res = sp.N(e, 15)
            else:
                res = getattr(sp, operation, sp.simplify)(e)
        latex_in = sp.latex(_p(expression)) if operation not in ("matrix_inverse", "eigen") else sp.latex(sp.Matrix(sp.sympify(expression)))
        latex_out = sp.latex(res) if not isinstance(res, dict) else str(res)
        numeric = None
        try:
            numeric = str(sp.N(res, 10)) if not isinstance(res, (list, dict)) else [str(sp.N(r, 10)) for r in res] if isinstance(res, list) else None
        except Exception:
            pass
        return {"operation": operation, "input": expression, "result": str(res), "numeric": numeric, "latex": latex_out,
                "_ui": [{"kind": "math", "payload": {"op": operation, "input": latex_in, "output": latex_out}}]}
    except Exception as ex:
        return {"error": f"{type(ex).__name__}: {ex}", "hint": "Use Python/SymPy syntax, e.g. x**2 - 4 = 0, sin(x)/x"}
