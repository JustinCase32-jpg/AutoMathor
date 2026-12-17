"""Evaluate expressions in a child process so runaway input can be killed."""

import multiprocessing as mp
from queue import Empty
from typing import Any

import sympy as sp

from app.parsing import ParseError, safe_parse

TIMEOUT_SECONDS = 5.0


class EvaluationTimeout(Exception):
    """Raised when evaluation exceeds the time limit."""


class EvaluationError(Exception):
    """Raised when evaluation fails for a non-parsing reason."""


def _worker(text: str, queue: Any) -> None:
    """Runs in the child process. Must be a top-level function (Windows spawn)."""
    try:
        expr = safe_parse(text)
        simplified = sp.simplify(expr)
        numeric = None if simplified.free_symbols else str(sp.N(simplified))
        queue.put(
            (
                "ok",
                {
                    "result": str(simplified),
                    "latex": sp.latex(simplified),
                    "numeric": numeric,
                },
            )
        )
    except ParseError as exc:
        queue.put(("parse_error", str(exc)))
    except Exception as exc:    # noqa: BLE001 - child must report every failure to the parent
        queue.put(("error", f"{type(exc).__name__}: {exc}"))


def evaluate(text: str) -> dict[str, Any]:
    ctx = mp.get_context("spawn")  # same behavior on Windows, Mac, and Linux
    queue = ctx.Queue()
    proc = ctx.Process(target=_worker, args=(text, queue))
    proc.start()
    proc.join(TIMEOUT_SECONDS)

    if proc.is_alive():
        proc.terminate()
        proc.join()
        raise EvaluationTimeout("Calculation took too long.")

    try:
        status, payload = queue.get(timeout=1)
    except Empty as exc:
        raise EvaluationError("Calculation failed unexpectedly.") from exc

    if status == "ok":
        return dict(payload)
    if status == "parse_error":
        raise ParseError(payload)
    raise EvaluationError(payload)