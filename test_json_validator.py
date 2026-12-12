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
            ('{"x": 1, "nested": {"x": 2}}', {"x": 1, "nested": {"x": 2}}),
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

    def test_rejects_duplicate_keys_at_any_object_depth(self):
        for text in ('{"x": 1, "x": 2}', '{"outer": {"x": 1, "x": 2}}'):
            with self.subTest(text=text), self.assertRaisesRegex(JSONValidationError, "Duplicate object key"):
                validate_json(text)

    def test_same_key_in_different_objects_is_allowed(self):
        self.assertEqual(validate_json('{"left": {"id": 1}, "right": {"id": 2}}'),
                         {"left": {"id": 1}, "right": {"id": 2}})

    def test_accepts_whitespace_and_escaped_key_equivalence_is_duplicate(self):
        self.assertEqual(validate_json(' \n { "x" : 1 } \t'), {"x": 1})
        with self.assertRaisesRegex(JSONValidationError, "Duplicate object key"):
            validate_json('{"a": 1, "\\u0061": 2}')

    def test_excessive_nesting_is_a_validation_error(self):
        with self.assertRaisesRegex(JSONValidationError, "nesting exceeds"):
            validate_json("[" * 1100 + "0" + "]" * 1100)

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

    def test_duplicate_key_stdin_returns_invalid_exit_code(self):
        code, out, err = self.run_cli([], '{"ok": true, "ok": false}')
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("Duplicate object key", err)


if __name__ == "__main__":
    unittest.main()
