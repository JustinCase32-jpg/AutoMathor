"""Safe parsing of user-supplied math expressions."""

import re

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

MAX_LEN = 200

# Layer 1: only these characters may appear at all.
# No quotes, underscores, brackets, or semicolons, which blocks most injection tricks.
ALLOWED_CHARS = re.compile(r"^[0-9A-Za-z\s+\-*/^().,]+$")

# Layer 2: only these names may appear. Anything else is rejected.
ALLOWED_NAMES = {
    # variables
    "x": sp.Symbol("x"),
    "y": sp.Symbol("y"),
    "z": sp.Symbol("z"),
    "t": sp.Symbol("t"),
    "n": sp.Symbol("n"),
    # constants
    "pi": sp.pi,
    "E": sp.E,
    "I": sp.I,
    # functions
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "exp": sp.exp,
    "ln": sp.log,
    "log": sp.log,
    "sqrt": sp.sqrt,
    "abs": sp.Abs,
}

# Names SymPy's generated code needs. Nothing else is available to eval.
# "__builtins__": {} stops Python from silently adding open, __import__, etc.
SAFE_GLOBALS: dict[str, object] = {
    "__builtins__": {},
    "Integer": sp.Integer,
    "Float": sp.Float,
    "Rational": sp.Rational,
    "Symbol": sp.Symbol,
    "Function": sp.Function,
}

TRANSFORMS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,  # makes ^ mean power instead of XOR
)


class ParseError(ValueError):
    """Raised when input is invalid or unsafe."""


def safe_parse(text: str) -> sp.Expr:
    if not text or not text.strip():
        raise ParseError("Expression is empty.")
    if len(text) > MAX_LEN:
        raise ParseError(f"Expression is too long (max {MAX_LEN} characters).")
    if not ALLOWED_CHARS.match(text):
        raise ParseError("Expression contains characters that are not allowed.")

    for name in re.findall(r"[A-Za-z]+", text):
        if name not in ALLOWED_NAMES:
            raise ParseError(f"Unknown name: '{name}'.")

    try:
                return parse_expr(
            text,
            local_dict=ALLOWED_NAMES,
            global_dict=SAFE_GLOBALS,
            transformations=TRANSFORMS,
        )
    except Exception as exc:  # SymPy can raise SyntaxError, TypeError, TokenError...
        raise ParseError(f"Could not parse expression: {exc}") from exc