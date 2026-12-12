#!/usr/bin/env python3
"""Validate a JSON document from a file or standard input."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, NoReturn, Sequence, TextIO


class JSONValidationError(ValueError):
    """Raised when input is not valid JSON (including ambiguous duplicate keys)."""

    def __init__(self, message: str, *, line: int | None = None, column: int | None = None):
        super().__init__(message)
        self.line = line
        self.column = column


def _reject_nonstandard_constant(token: str) -> NoReturn:
    # Python's json module accepts NaN and Infinity by default, though RFC JSON does not.
    raise JSONValidationError(f"Non-standard JSON constant: {token}")


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Build an object while rejecting names repeated within that object."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise JSONValidationError(f"Duplicate object key: {key!r}")
        result[key] = value
    return result


def validate_json(text: str) -> Any:
    """Parse and return a JSON value, raising JSONValidationError on invalid input.

    All JSON values are accepted, including scalars and null. Duplicate object keys
    are rejected to avoid ambiguous interpretations. Non-string arguments raise
    TypeError, while syntax errors include the parser's line and column.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    try:
        return json.loads(
            text,
            parse_constant=_reject_nonstandard_constant,
            object_pairs_hook=_reject_duplicate_keys,
        )
    except json.JSONDecodeError as exc:
        raise JSONValidationError(exc.msg, line=exc.lineno, column=exc.colno) from exc
    except RecursionError as exc:
        raise JSONValidationError("JSON nesting exceeds parser limits") from exc


def _read_input(source: str, stdin: TextIO) -> tuple[str, str]:
    if source == "-":
        return stdin.read(), "<stdin>"

    path = Path(source)
    return path.read_text(encoding="utf-8"), str(path)


def main(argv: Sequence[str] | None = None, *, stdin: TextIO | None = None,
         stdout: TextIO | None = None, stderr: TextIO | None = None) -> int:
    """CLI entry point. Returns 0 for valid JSON, 1 for invalid JSON, 2 for I/O errors."""
    stdin = stdin if stdin is not None else sys.stdin
    stdout = stdout if stdout is not None else sys.stdout
    stderr = stderr if stderr is not None else sys.stderr

    parser = argparse.ArgumentParser(description="Validate a JSON file or standard input.")
    parser.add_argument("source", nargs="?", default="-",
                        help="JSON file to validate, or '-' for standard input (default)")
    args = parser.parse_args(argv)

    try:
        text, label = _read_input(args.source, stdin)
    except (OSError, UnicodeError) as exc:
        print(f"{args.source}: unable to read input: {exc}", file=stderr)
        return 2

    try:
        validate_json(text)
    except JSONValidationError as exc:
        location = f" at line {exc.line}, column {exc.column}" if exc.line is not None else ""
        print(f"{label}: invalid JSON{location}: {exc}", file=stderr)
        return 1

    print(f"{label}: valid JSON", file=stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
