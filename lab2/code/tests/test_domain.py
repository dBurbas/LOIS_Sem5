import unittest

from domain.fuzzy_set import SCALE, FuzzySet, format_degree
from domain.knowledge_base import KnowledgeBase
from domain.natural_sort import natural_key
from domain.rule_table import RuleTable


class FuzzySetTests(unittest.TestCase):
    def test_add_and_get_membership(self):
        s = FuzzySet()
        s.add(("y1", SCALE // 2))
        self.assertEqual(s.get_membership("y1"), SCALE // 2)

    def test_get_membership_default(self):
        s = FuzzySet()
        self.assertEqual(s.get_membership("y1"), 0)
        self.assertEqual(s.get_membership("y1", 5), 5)

    def test_add_overwrites_degree(self):
        s = FuzzySet()
        s.add(("y1", 1))
        s.add(("y1", 2))
        self.assertEqual(s.get_membership("y1"), 2)

    def test_add_accepts_boundary_degrees(self):
        s = FuzzySet()
        s.add(("y1", 0))
        s.add(("y2", SCALE))
        self.assertEqual(s.get_membership("y1"), 0)
        self.assertEqual(s.get_membership("y2"), SCALE)

    def test_add_rejects_degree_below_zero(self):
        s = FuzzySet()
        with self.assertRaises(ValueError):
            s.add(("y1", -1))

    def test_add_rejects_degree_above_one(self):
        s = FuzzySet()
        with self.assertRaises(ValueError):
            s.add(("y1", SCALE + 1))

    def test_remove_deletes_element(self):
        s = FuzzySet()
        s.add(("y1", 1))
        s.remove("y1")
        self.assertEqual(s.elements, set())

    def test_remove_missing_element_raises(self):
        s = FuzzySet()
        with self.assertRaises(KeyError):
            s.remove("y1")

    def test_elements_and_membership_pairs(self):
        s = FuzzySet()
        s.add(("y1", 3))
        s.add(("y2", 4))
        self.assertEqual(s.elements, {"y1", "y2"})
        self.assertEqual(s.membership_pairs, {("y1", 3), ("y2", 4)})


class FormatDegreeTests(unittest.TestCase):
    def test_zero_and_one(self):
        self.assertEqual(format_degree(0), "0")
        self.assertEqual(format_degree(SCALE), "1")

    def test_half(self):
        self.assertEqual(format_degree(SCALE // 2), "0.5")

    def test_trailing_zeros_stripped(self):
        self.assertEqual(format_degree(1_500_000_000_000), "1.5")

    def test_twelve_fraction_digits(self):
        self.assertEqual(format_degree(123_456_789_012), "0.123456789012")


class NaturalKeyTests(unittest.TestCase):
    def test_numbers_compare_by_value(self):
        names = ["y10", "y2", "y1"]
        self.assertEqual(sorted(names, key=natural_key), ["y1", "y2", "y10"])

    def test_digits_before_letters(self):
        self.assertLess(natural_key("1a"), natural_key("a1"))

    def test_case_insensitive(self):
        self.assertEqual(natural_key("Y2"), natural_key("y2"))


class RuleTableTests(unittest.TestCase):
    def table(self):
        return RuleTable(["x1", "x2"], ["y1", "y2"], [[1, 2], [3, 4]])

    def test_degree_lookup(self):
        t = self.table()
        self.assertEqual(t.degree("x1", "y2"), 2)
        self.assertEqual(t.degree("x2", "y1"), 3)

    def test_unknown_element_raises(self):
        t = self.table()
        with self.assertRaises(KeyError):
            t.degree("x3", "y1")
        with self.assertRaises(KeyError):
            t.degree("x1", "y3")

    def test_elements_are_copied(self):
        xs, ys = ["x1", "x2"], ["y1", "y2"]
        t = RuleTable(xs, ys, [[1, 2], [3, 4]])
        xs.append("x3")
        ys.append("y3")
        self.assertEqual(t.x_elements, ["x1", "x2"])
        self.assertEqual(t.y_elements, ["y1", "y2"])

    def test_composition(self):
        t = RuleTable(
            ["x1", "x2"],
            ["y1", "y2"],
            [[SCALE, SCALE // 4], [SCALE // 2, SCALE // 2]],
        )
        a = FuzzySet()
        a.add(("x1", SCALE))
        a.add(("x2", SCALE // 2))
        result = t.composition(a)
        self.assertEqual(result.get_membership("y1"), SCALE)
        self.assertEqual(result.get_membership("y2"), SCALE // 4)

    def test_composition_with_empty_premise_gives_zeros(self):
        t = self.table()
        result = t.composition(FuzzySet())
        self.assertEqual(result.get_membership("y1"), 0)
        self.assertEqual(result.get_membership("y2"), 0)

    def test_format_matrix_contains_elements(self):
        text = self.table().format_matrix()
        self.assertIn("x1", text)
        self.assertIn("x2", text)
        self.assertIn("y1", text)
        self.assertIn("y2", text)


class KnowledgeBaseTests(unittest.TestCase):
    def test_properties(self):
        table = RuleTable(["x1"], ["y1"], [[SCALE]])
        consequent = FuzzySet()
        consequent.add(("y1", SCALE))
        kb = KnowledgeBase("A", table, consequent)
        self.assertEqual(kb.premise_name, "A")
        self.assertIs(kb.rule_table, table)
        self.assertIs(kb.consequent, consequent)


if __name__ == "__main__":
    unittest.main()
