"""Unit tests for the JSON validator utility."""

import io
import json
import tempfile
import unittest
from pathlib import Path

from json_validator import JSONValidationError, main, validate_json


class ValidateJSONTests(unittest.TestCase):
    def test_valid_values(self):
        cases = [
            ('{"name": "Ada", "active": true}', {"name": "Ada", "active": True}),
            ('[1, -2.5, "x", null]', [1, -2.5, "x", None]),
            ('"hello"', "hello"),
            ("42", 42),
            ("false", False),
            ("null", None),
            ("{}", {}),
            ("[]", []),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(validate_json(text), expected)

    def test_invalid_syntax_raises_with_location(self):
        with self.assertRaises(JSONValidationError) as caught:
            validate_json('{\n  "key": }')
        self.assertEqual(caught.exception.line, 2)
        self.assertIsNotNone(caught.exception.column)

    def test_rejects_trailing_data(self):
        with self.assertRaises(JSONValidationError):
            validate_json('{} trailing')

    def test_rejects_nonstandard_constants(self):
        for token in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(token=token), self.assertRaises(JSONValidationError):
                validate_json(token)

    def test_non_string_input_is_a_programmer_error(self):
        with self.assertRaises(TypeError):
            validate_json({"key": "value"})


class CommandLineTests(unittest.TestCase):
    def run_cli(self, argv, input_text=""):
        stdout, stderr = io.StringIO(), io.StringIO()
        code = main(argv, stdin=io.StringIO(input_text), stdout=stdout, stderr=stderr)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_valid_stdin(self):
        code, out, err = self.run_cli([], '{"ok": true}')
        self.assertEqual(code, 0)
        self.assertIn("valid JSON", out)
        self.assertEqual(err, "")

    def test_invalid_stdin_has_location(self):
        code, out, err = self.run_cli([], '{\n bad')
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("invalid JSON at line 2, column", err)

    def test_valid_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            path.write_text(json.dumps({"answer": 42}), encoding="utf-8")
            code, out, err = self.run_cli([str(path)])
        self.assertEqual(code, 0)
        self.assertIn("valid JSON", out)
        self.assertEqual(err, "")

    def test_missing_file_is_reported(self):
        code, out, err = self.run_cli(["/path/that/does/not/exist.json"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("unable to read input", err)

    def test_invalid_utf8_file_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_bytes(b"\xff")
            code, out, err = self.run_cli([str(path)])
        self.assertEqual(code, 2)
        self.assertIn("unable to read input", err)


if __name__ == "__main__":
    unittest.main()
