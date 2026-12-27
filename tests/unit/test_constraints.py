import unittest

import promptlint.core  # noqa: F401  (avoids circular import)

from promptlint.core.types import Constraint
from promptlint.evaluators.constraints import evaluate_constraint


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


class ContainsTermsTests(unittest.TestCase):
    def _run(self, text, rule_type="contains", **rules):
        constraint = Constraint(
            name="c",
            description="",
            kind="content",
            weight=1.0,
            rules={"type": rule_type, **rules},
        )
        return evaluate_constraint(text, constraint)

    def test_scalar_terms_english_complete(self) -> None:
        r = self._run("I like apple pie", terms="apple")
        self.assertEqual(r.score, 1.0)
        self.assertEqual(r.details["matches"], ["apple"])

    def test_scalar_terms_english_partial_not_matched(self) -> None:
        # chars of "apple" (a, p, l, e) all appear in "paper"; must not match
        r = self._run("paper", terms="apple")
        self.assertEqual(r.score, 0.0)
        self.assertEqual(r.details["matches"], [])

    def test_scalar_terms_chinese_complete(self) -> None:
        r = self._run("我喜欢咖啡", terms="咖啡")
        self.assertEqual(r.score, 1.0)
        self.assertEqual(r.details["matches"], ["咖啡"])

    def test_scalar_terms_chinese_partial_not_matched(self) -> None:
        r = self._run("我喜欢咖喱", terms="咖啡")
        self.assertEqual(r.score, 0.0)
        self.assertEqual(r.details["matches"], [])

    def test_not_contains_scalar(self) -> None:
        self.assertEqual(self._run("paper", "not_contains", terms="apple").score, 1.0)
        r = self._run("apple", "not_contains", terms="apple")
        self.assertEqual(r.score, 0.0)
        self.assertEqual(r.details["matches"], ["apple"])
        self.assertEqual(self._run("我喜欢咖喱", "not_contains", terms="咖啡").score, 1.0)

    def test_term_shorthand(self) -> None:
        self.assertEqual(self._run("apple", term="apple").score, 1.0)
        self.assertEqual(self._run("paper", term="apple").score, 0.0)

    def test_list_regression(self) -> None:
        r = self._run("apple and 咖啡", terms=["apple", "咖啡", "pear", ""])
        self.assertEqual(r.score, 1.0)
        self.assertEqual(r.details["matches"], ["apple", "咖啡"])
        self.assertEqual(self._run("paper", terms=["apple", "pear"]).score, 0.0)

    def test_empty_terms_skipped(self) -> None:
        self.assertEqual(self._run("abc", terms="").details["matches"], [])
        self.assertEqual(self._run("abc", terms=[None, ""]).details["matches"], [])
        self.assertEqual(self._run("abc", "not_contains", terms=None).score, 1.0)


if __name__ == "__main__":
    unittest.main()
