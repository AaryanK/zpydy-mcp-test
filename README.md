# zpydy-mcp-test

A small repository for testing the DragonZpyder MCP integration.

## JSON validation utility

`json_validator.py` is a dependency-free Python utility for checking whether an input is valid JSON. It accepts all JSON value types, rejects non-standard constants such as `NaN` and `Infinity`, and gives syntax-error line and column details.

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

The `validate_json(text)` function is also available for Python callers. It returns the parsed Python value, raises `JSONValidationError` for malformed JSON, and raises `TypeError` if `text` is not a string.

### Tests

Run the standard-library unit tests from the repository root:

```sh
python -m unittest -v
```

## DragonZpyder assistant capabilities

DragonZpyder is an AI assistant that can help with tasks such as:

- Answering questions, explaining concepts, drafting and editing text, and translating.
- Researching current public information using available sources, with citations and clear notes about uncertainty.
- Working with authorized connected-app data and actions, subject to the account's access and any required approval.
- Reading supported user-provided documents and analyzing data; creating downloadable documents, spreadsheets, presentations, images, and audio when requested and supported.
- Writing, reviewing, and testing code in an isolated environment, and creating artifacts for download.
- Planning finite or recurring workflows when explicitly requested and supported by the workflow service.
- Personalizing supported interface preferences when explicitly requested.

Capabilities depend on the tools enabled for a session, provider permissions, available inputs, and service limits. A successful tool call or a generated draft does not by itself prove an external effect; connected actions may require review, and results should be verified where possible. DragonZpyder does not merge or otherwise change external resources unless the user explicitly asks and the applicable authorization permits it.
