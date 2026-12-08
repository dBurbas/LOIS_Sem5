import os
import tempfile
import unittest

from domain.fuzzy_set import SCALE
from src.parser.parser import ParseError, Parser


def parse_text(text):
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "kb.txt")
        with open(path, "w", encoding="utf-8") as file:
            file.write(text)
        return Parser.process_knowledge_base(path)


class ParserValidFileTests(unittest.TestCase):
    def test_valid_file(self):
        kb = parse_text("A\n\ny1 y2\n0.2 0.5\n\nx1 x2\n0.3 0.8\n0.9 0.2\n")
        self.assertEqual(kb.premise_name, "A")
        self.assertEqual(kb.consequent.elements, {"y1", "y2"})
        self.assertEqual(kb.consequent.get_membership("y1"), 200_000_000_000)
        self.assertEqual(kb.consequent.get_membership("y2"), 500_000_000_000)
        self.assertEqual(kb.rule_table.x_elements, ["x1", "x2"])
        self.assertEqual(kb.rule_table.degree("x1", "y1"), 300_000_000_000)
        self.assertEqual(kb.rule_table.degree("x1", "y2"), 800_000_000_000)
        self.assertEqual(kb.rule_table.degree("x2", "y1"), 900_000_000_000)
        self.assertEqual(kb.rule_table.degree("x2", "y2"), 200_000_000_000)

    def test_rule_table_may_come_first(self):
        kb = parse_text("A\n\nx1 x2\n0.3 0.8\n0.9 0.2\n\ny1 y2\n0.2 0.5\n")
        self.assertEqual(kb.consequent.get_membership("y1"), 200_000_000_000)
        self.assertEqual(kb.consequent.get_membership("y2"), 500_000_000_000)
        self.assertEqual(kb.rule_table.degree("x2", "y1"), 900_000_000_000)

    def test_elements_sorted_naturally(self):
        kb = parse_text("A\n\ny2 y1\n0.5 0.2\n\nx2 x1\n0.2 0.9\n0.8 0.3\n")
        self.assertEqual(kb.rule_table.x_elements, ["x1", "x2"])
        self.assertEqual(kb.rule_table.y_elements, ["y1", "y2"])
        self.assertEqual(kb.consequent.get_membership("y1"), 200_000_000_000)
        self.assertEqual(kb.consequent.get_membership("y2"), 500_000_000_000)
        self.assertEqual(kb.rule_table.degree("x1", "y1"), 300_000_000_000)
        self.assertEqual(kb.rule_table.degree("x1", "y2"), 800_000_000_000)
        self.assertEqual(kb.rule_table.degree("x2", "y1"), 900_000_000_000)
        self.assertEqual(kb.rule_table.degree("x2", "y2"), 200_000_000_000)

    def test_comments_and_extra_blank_lines_ignored(self):
        kb = parse_text("# file\n\nA\n\n// table\n\n\ny1 y2\n0.2 0.5\n\nx1\n0.3 0.8\n")
        self.assertEqual(kb.premise_name, "A")
        self.assertEqual(kb.consequent.get_membership("y2"), 500_000_000_000)
        self.assertEqual(kb.rule_table.degree("x1", "y1"), 300_000_000_000)

    def test_bom_stripped(self):
        kb = parse_text("\ufeffA\n\ny1 y2\n0.2 0.5\n\nx1\n0.3 0.8\n")
        self.assertEqual(kb.premise_name, "A")

    def test_degree_formats(self):
        kb = parse_text(
            "A\n\ny1 y2 y3\n0 1 1.000000000000\n\nx1\n0.500000000000 0.123456789012 0.5\n"
        )
        self.assertEqual(kb.consequent.get_membership("y1"), 0)
        self.assertEqual(kb.consequent.get_membership("y2"), SCALE)
        self.assertEqual(kb.consequent.get_membership("y3"), SCALE)
        self.assertEqual(kb.rule_table.degree("x1", "y1"), SCALE // 2)
        self.assertEqual(kb.rule_table.degree("x1", "y2"), 123_456_789_012)
        self.assertEqual(kb.rule_table.degree("x1", "y3"), SCALE // 2)

    def test_identical_tables_first_taken_as_consequent(self):
        kb = parse_text("A\n\ny1\n0.2\n\nx1\n0.3\n")
        self.assertEqual(kb.consequent.elements, {"y1"})
        self.assertEqual(kb.consequent.get_membership("y1"), 200_000_000_000)
        self.assertEqual(kb.rule_table.x_elements, ["x1"])
        self.assertEqual(kb.rule_table.degree("x1", "y1"), 300_000_000_000)


class ParserErrorTests(unittest.TestCase):
    def assert_error(self, text):
        with self.assertRaises(ParseError):
            parse_text(text)

    def test_empty_file(self):
        self.assert_error("\n\n")

    def test_bad_header(self):
        self.assert_error("A B\n\ny1\n0.5\n\nx1\n0.3\n")

    def test_header_not_a_name(self):
        self.assert_error("1A\n\ny1\n0.5\n\nx1\n0.3\n")

    def test_no_blank_line_after_header(self):
        self.assert_error("A\ny1 y2\n0.2 0.5\n\nx1\n0.3 0.8\n")

    def test_single_table(self):
        self.assert_error("A\n\ny1 y2\n0.2 0.5\n")

    def test_three_tables(self):
        self.assert_error("A\n\ny1 y2\n0.2 0.5\n\nx1\n0.3 0.8\n\nz1\n0.1\n")

    def test_duplicate_domain_elements(self):
        self.assert_error("A\n\ny1 y1\n0.2 0.5\n\nx1\n0.3 0.8\n")

    def test_bad_element_name(self):
        self.assert_error("A\n\n1y y2\n0.2 0.5\n\nx1\n0.3 0.8\n")

    def test_degree_above_one(self):
        self.assert_error("A\n\ny1 y2\n0.2 1.5\n\nx1\n0.3 0.8\n")

    def test_long_fraction(self):
        self.assert_error("A\n\ny1 y2\n0.1 0.1234567890123\n\nx1\n0.3 0.8\n")

    def test_degree_without_leading_zero(self):
        self.assert_error("A\n\ny1 y2\n0.2 .5\n\nx1\n0.3 0.8\n")

    def test_negative_degree(self):
        self.assert_error("A\n\ny1 y2\n0.2 -0.5\n\nx1\n0.3 0.8\n")

    def test_tables_not_separated(self):
        self.assert_error("A\n\ny1 y2\n0.2 0.5\nx1\n0.3 0.8\n")

    def test_no_degree_rows(self):
        self.assert_error("A\n\ny1 y2\n\nx1\n0.3 0.8\n")

    def test_inconsistent_row_length(self):
        self.assert_error("A\n\ny1 y2\n0.2 0.5\n\nx1 x2\n0.3 0.8\n0.9 0.2 0.1\n")

    def test_no_consequent_table(self):
        self.assert_error("A\n\ny1 y2\n0.2 0.5\n0.1 0.4\n\nx1 x2\n0.3 0.8\n0.9 0.2\n")

    def test_error_reports_line_number(self):
        with self.assertRaises(ParseError) as context:
            parse_text("A\n\ny1 y2\n0.2 abc\n\nx1\n0.3 0.8\n")
        self.assertEqual(context.exception.line_no, 4)


if __name__ == "__main__":
    unittest.main()
