import os
import tempfile
import unittest

from domain.fuzzy_set import FuzzySet, SCALE
from engine.engine import BackwardInferenceEngine
from engine.operations import bounded_product_t_norm, lukasevich_implication
from main import format_blocks, format_consequent, format_system
from parser.parser import Parser

SOURCE_DIR = os.path.join(os.path.dirname(__file__), os.pardir, "source")


def kb_from_source(name):
    return Parser.process_knowledge_base(os.path.join(SOURCE_DIR, name))


def kb_from_text(text):
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "kb.txt")
        with open(path, "w", encoding="utf-8") as file:
            file.write(text)
        return Parser.process_knowledge_base(path)


class OperationsTests(unittest.TestCase):
    def test_bounded_product_boundaries(self):
        self.assertEqual(bounded_product_t_norm(0, SCALE), 0)
        self.assertEqual(bounded_product_t_norm(SCALE, SCALE), SCALE)
        self.assertEqual(
            bounded_product_t_norm(8 * SCALE // 10, 9 * SCALE // 10), 7 * SCALE // 10
        )
        self.assertEqual(bounded_product_t_norm(SCALE // 10, SCALE // 10), 0)

    def test_implication_boundaries(self):
        self.assertEqual(lukasevich_implication(SCALE, 0), 0)
        self.assertEqual(lukasevich_implication(0, SCALE), SCALE)
        self.assertEqual(lukasevich_implication(SCALE // 2, SCALE // 2), SCALE)
        self.assertEqual(lukasevich_implication(0, 0), SCALE)


class FormatTests(unittest.TestCase):
    def test_example3_system(self):
        self.assertEqual(
            format_system(kb_from_source("example3.txt")),
            "Система уравнений:\n"
            "(0.7 /~\\ A(x1)) \\~/ (0.7 /~\\ A(x2)) = 0.7\n"
            "(0.1 /~\\ A(x1)) \\~/ (0.3 /~\\ A(x2)) = 0.3\n"
            "(0.2 /~\\ A(x1)) \\~/ (0.1 /~\\ A(x2)) = 0.2",
        )

    def test_consequent_sorted_naturally(self):
        fs = FuzzySet()
        for name in ("x10", "x1", "x2"):
            fs.add((name, SCALE // 2))
        self.assertEqual(
            format_consequent(fs).splitlines()[0].split(), ["x1", "x2", "x10"]
        )


class BackwardInferenceTests(unittest.TestCase):
    def test_draft_example_greatest_solution(self):
        kb = kb_from_source("draft_example.txt")
        greatest, covers, minimized = BackwardInferenceEngine(kb).solve()
        self.assertEqual(greatest, {"x1": 8 * SCALE // 10, "x2": 6 * SCALE // 10})
        self.assertEqual(covers, [frozenset({"x1", "x2"})])
        self.assertEqual(minimized, [frozenset({"x1", "x2"})])

    def test_example1_no_solutions(self):
        kb = kb_from_source("example1.txt")
        self.assertIsNone(BackwardInferenceEngine(kb).solve())

    def test_example3_unique_solution_output(self):
        kb = kb_from_source("example3.txt")
        greatest, covers, minimized = BackwardInferenceEngine(kb).solve()
        expected = "((A(x1)=1) /~\\ (A(x2)=1))"
        self.assertEqual(format_blocks(kb, greatest, covers), expected)
        self.assertEqual(format_blocks(kb, greatest, minimized), expected)

    def test_family_is_minimized(self):
        # Теория, п. 7.2: B = (0.7, 0.3), R(x1,y1)=0.9, R(x2,y1)=0.8,
        # R(x1,y2)=0.5, R(x2,y2)=0.4 (в файле строки = Y, столбцы = X).
        kb = kb_from_text("A\n\ny1 y2\n0.7 0.3\n\nx1 x2\n0.9 0.8\n0.5 0.4\n")
        greatest, covers, minimized = BackwardInferenceEngine(kb).solve()
        self.assertEqual(greatest, {"x1": 8 * SCALE // 10, "x2": 9 * SCALE // 10})
        self.assertEqual(
            covers,
            [
                frozenset({"x1"}),
                frozenset({"x1", "x2"}),
                frozenset({"x2"}),
            ],
        )
        self.assertEqual(minimized, [frozenset({"x1"}), frozenset({"x2"})])
        self.assertEqual(
            format_blocks(kb, greatest, covers),
            "((A(x1)=0.8) /~\\ (0 <= A(x2) <= 0.9)) "
            "\\~/\n((A(x1)=0.8) /~\\ (A(x2)=0.9)) "
            "\\~/\n((0 <= A(x1) <= 0.8) /~\\ (A(x2)=0.9))",
        )
        self.assertEqual(
            format_blocks(kb, greatest, minimized),
            "((A(x1)=0.8) /~\\ (0 <= A(x2) <= 0.9)) "
            "\\~/\n((0 <= A(x1) <= 0.8) /~\\ (A(x2)=0.9))",
        )

    def test_composition_control(self):
        kb = kb_from_source("draft_example.txt")
        greatest, _, _ = BackwardInferenceEngine(kb).solve()
        premise = FuzzySet()
        for x, degree in greatest.items():
            premise.add((x, degree))
        composed = kb.rule_table.composition(premise)
        for y in kb.rule_table.y_elements:
            self.assertEqual(
                composed.get_membership(y), kb.consequent.get_membership(y)
            )

    def test_zero_premise_is_not_a_solution(self):
        kb = kb_from_source("example3.txt")
        composed = kb.rule_table.composition(FuzzySet())
        self.assertNotEqual(
            [composed.get_membership(y) for y in kb.rule_table.y_elements],
            [kb.consequent.get_membership(y) for y in kb.rule_table.y_elements],
        )


if __name__ == "__main__":
    unittest.main()
