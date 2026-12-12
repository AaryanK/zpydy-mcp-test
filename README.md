# zpydy-mcp-test

A small repository for testing the DragonZpyder MCP integration.

## JSON validation utility

`json_validator.py` is a dependency-free Python utility for checking whether an input is valid JSON. It accepts all JSON value types, rejects non-standard constants such as `NaN` and `Infinity`, rejects duplicate object keys (including keys that become equal after JSON escape decoding), and gives syntax-error line and column details.

### Requirements

Python 3.10 or newer.

### Usage

Validate JSON from standard input:

```sh
printf '{"ok": true}' | python json_validator.py
```

Validate a file:

```sh
python json_validator.py path/to/input.json
```

Use `-` (the default) as the source to read standard input. Exit codes are `0` for valid JSON, `1` for invalid JSON, and `2` when the input file cannot be read. On success, the utility prints a short confirmation; errors are written to standard error.

The `validate_json(text)` function is also available for Python callers. It returns the parsed Python value, raises `JSONValidationError` for malformed JSON or duplicate object keys, and raises `TypeError` if `text` is not a string.

### Tests

Run the standard-library unit tests from the repository root:

```sh
python -m unittest -v
```
