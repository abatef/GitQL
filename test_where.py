import unittest
from unittest.mock import patch

from gitql import GitQL


class TestWhere(unittest.TestCase):
    def setUp(self):
        with patch("gitql.PromptSession"), patch("gitql.Context"):
            self.query = GitQL()
        row = {"number": 7, "state": "open"}
        self.query.ctx.get_value.side_effect = row.__getitem__

    def evaluate(self, clause):
        self.query.initialize("SELECT * FROM owner.repo.issues WHERE " + clause)
        return self.query.parser.parse().eval(self.query.ctx)

    def test_numeric_column_and_literal(self):
        self.assertTrue(self.evaluate("number < 10"))

    def test_quoted_numbers_remain_strings(self):
        with self.assertRaises(RuntimeError):
            self.evaluate("number = '7'")

    def test_arithmetic_binds_before_comparison_and_logic(self):
        self.assertTrue(self.evaluate("number + 2 * 3 = 13 AND state = 'open'"))

    def test_subtraction_is_left_associative(self):
        self.assertEqual(self.evaluate("number - 3 - 1"), 3)

    def test_division_preserves_fractional_results(self):
        self.assertTrue(self.evaluate("number / 2 > 3"))

    def test_division_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            self.evaluate("number / 0")

    def test_semicolon_ends_condition(self):
        self.assertTrue(self.evaluate("state = 'open';"))

    def test_order_by_ends_condition_and_keeps_limit(self):
        self.assertTrue(self.evaluate("state = 'open' ORDER BY number DESC LIMIT 2;"))
        self.query.ctx.set_limit.assert_called_once_with(2)

    def test_limit_ends_condition(self):
        self.assertFalse(self.evaluate("state = 'closed' LIMIT 1;"))
        self.query.ctx.set_limit.assert_called_once_with(1)
