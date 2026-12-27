import unittest

from promptlint.core.types import Constraint
from promptlint.evaluators.constraints import ConstraintResult, evaluate_constraint


class ConstraintTests(unittest.TestCase):
    def test_count_rule(self) -> None:
        constraint = Constraint(
            name="bullets",
            description="",
            kind="format",
            weight=1.0,
            rules={"type": "count", "pattern": r"^\s*[-*]\s+", "exact": 2},
        )
        text = "- one\n- two\n"
        result = evaluate_constraint(text, constraint)
        self.assertEqual(result.score, 1.0)

    def _json(self, text: str, expect: str = "") -> ConstraintResult:
        constraint = Constraint(
            name="json", description="", kind="format", weight=1.0,
            rules={"type": "json", "expect": expect} if expect else {"type": "json"},
        )
        return evaluate_constraint(text, constraint)

    def test_json_rejects_non_json_constants(self) -> None:
        for text in ('{"n":NaN}', "[Infinity]", '{"x":[-Infinity]}'):
            with self.subTest(text=text):
                result = self._json(text)
                self.assertEqual(result.score, 0.0)
                self.assertEqual(result.details["status"], "invalid_json")

    def test_json_accepts_constant_words_in_strings_and_plain_values(self) -> None:
        for text in ('{"n":"NaN"}', "[3.5,null]"):
            with self.subTest(text=text):
                self.assertEqual(self._json(text).score, 1.0)

    def test_json_expect_type_still_checked(self) -> None:
        result = self._json("[1]", expect="object")
        self.assertEqual(result.score, 0.0)
        self.assertEqual(result.details["status"], "not_object")

    def test_json_rule(self) -> None:
        constraint = Constraint(
            name="json",
            description="",
            kind="format",
            weight=1.0,
            rules={"type": "json", "expect": "object"},
        )
        result = evaluate_constraint('{"a": 1}', constraint)
        self.assertEqual(result.score, 1.0)

    def test_all_lines_match_rule(self) -> None:
        constraint = Constraint(
            name="lines",
            description="",
            kind="structure",
            weight=1.0,
            rules={"type": "all_lines_match", "pattern": r"^\s*\d+\.",},
        )
        text = "1. a\n2. b\n"
        result = evaluate_constraint(text, constraint)
        self.assertEqual(result.score, 1.0)


if __name__ == "__main__":
    unittest.main()
