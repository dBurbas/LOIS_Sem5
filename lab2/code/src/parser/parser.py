# Лабораторная работа №2 по дисциплине ЛОИС
# Выполнена студентами группы 421702 Бурбасом Дмитрием Юрьевичем и
# Башурой Артемом Олеговичем
#
# Файл класса парсера: перевод файла базы знаний формата ЛР2 (заголовок с
# именем предиката посылки, таблица следствия, таблица правила) во внутреннюю
# структуру данных KnowledgeBase.
# 08.12.2026
# Источники:
# Голенков, В. В. Логические основы интеллектуальных систем. Практикум /
# В. В. Голенков [и др.]. – Минск : БГУИР, 2011.
#
# Python Software Foundation: re — Regular expression operations
# [Электронный ресурс]. – Режим доступа:
# https://docs.python.org/3/library/re.html. – Дата доступа: 08.12.2026.

import re

from domain.fuzzy_set import SCALE, FuzzySet
from domain.knowledge_base import KnowledgeBase
from domain.natural_sort import natural_key
from domain.rule_table import RuleTable


class ParseError(ValueError):
    """Некорректный файл базы знаний: нарушение грамматики ЛР2."""

    def __init__(self, message: str, line_no: int | None = None):
        self.line_no = line_no
        prefix = f"Строка {line_no}: " if line_no is not None else ""
        super().__init__(prefix + message)


_NAME_RE = re.compile(r"[A-Za-z][A-Za-z0-9]*")
_DEGREE_RE = re.compile(r"1(?:\.0{1,12})?|0(?:\.[0-9]{1,12})?")
_COMMENT_PREFIXES = ("#", "//")
_MAX_FRACTION_DIGITS = 12


def _degree_to_scaled(text: str) -> int:
    """Переводит строку степени в целочисленный масштаб SCALE.

    Примеры: '0.5' -> 500000000000, '1' -> SCALE, '0' -> 0. Строка обязана
    пройти проверку _DEGREE_RE, поэтому дробная часть здесь не длиннее
    12 знаков.
    """
    whole, _, fraction = text.partition(".")
    return int(whole) * SCALE + int(fraction.ljust(_MAX_FRACTION_DIGITS, "0"))


class Parser:
    """Разбор файла базы знаний

    Файл состоит из блоков непустых строк, разделенных пустыми строками:
    первый блок — имя предиката посылки, дальше две таблицы (следствие и
    правило) в любом порядке.
    """

    @staticmethod
    def process_knowledge_base(filename: str) -> KnowledgeBase:
        """Главная функция: файл -> KnowledgeBase; при нарушении грамматики — ParseError."""
        blocks = Parser._read_blocks(filename)
        if not blocks:
            raise ParseError("файл пуст: ожидается имя предиката посылки")
        premise_name = Parser._read_header(blocks[0])
        tables = [Parser._read_table(block) for block in blocks[1:]]
        if len(tables) != 2:
            raise ParseError(
                "в файле должны быть ровно две таблицы — следствие и правило, "
                f"разделенные пустой строкой, а таблиц: {len(tables)}"
            )
        consequent_table, rule_table = Parser._assign_roles(tables)
        return Parser._build_knowledge_base(premise_name, consequent_table, rule_table)

    @staticmethod
    def _read_blocks(filename: str) -> list[list[tuple[int, str]]]:
        """Читает файл и режет его на блоки непустых строк.

        Блоки разделяются пустыми строками: первый блок — заголовок, остальные
        — таблицы. Каждая строка блока — пара (номер строки в файле, текст);
        пробелы по краям строк убираются, строки-комментарии выбрасываются.
        """
        blocks: list[list[tuple[int, str]]] = []
        current: list[tuple[int, str]] = []
        with open(filename, "r", encoding="utf-8-sig") as file:
            for line_no, raw_line in enumerate(file, start=1):
                line = raw_line.strip()
                if line.startswith(_COMMENT_PREFIXES):
                    continue
                if line == "":
                    if current:
                        blocks.append(current)
                        current = []
                else:
                    current.append((line_no, line))
        if current:
            blocks.append(current)
        return blocks

    @staticmethod
    def _read_header(block: list[tuple[int, str]]) -> str:
        """Проверяет первый блок: имя предиката посылки и пустая строка после него.

        Если в блоке есть вторая строка, значит после имени не оставили пустую
        строку и заголовок склеился с таблицей.
        """
        line_no, line = block[0]
        if _NAME_RE.fullmatch(line) is None:
            raise ParseError(
                f"ожидается имя предиката посылки, получено '{line}'", line_no
            )
        if len(block) > 1:
            raise ParseError(
                "после имени предиката посылки ожидается пустая строка", block[1][0]
            )
        return line

    @staticmethod
    def _read_table(
        block: list[tuple[int, str]],
    ) -> tuple[int, list[str], list[list[int]]]:
        """Разбирает блок-таблицу: строка элементов и строки степеней.

        Возвращает (номер строки элементов, элементы, строки степеней);
        степени уже переведены в целочисленный масштаб SCALE.
        """
        elements_line_no, elements_line = block[0]
        elements = elements_line.split()
        for token in elements:
            if _NAME_RE.fullmatch(token) is None:
                raise ParseError(
                    f"'{token}' не является именем элемента домена", elements_line_no
                )
        if len(set(elements)) != len(elements):
            raise ParseError("элементы домена повторяются", elements_line_no)

        rows: list[list[int]] = []
        for row_line_no, row_line in block[1:]:
            row: list[int] = []
            for token in row_line.split():
                if _DEGREE_RE.fullmatch(token) is None:
                    if _NAME_RE.fullmatch(token) is not None:
                        raise ParseError(
                            "в строке степеней встретилось имя элемента — таблицы "
                            "должны разделяться пустой строкой",
                            row_line_no,
                        )
                    raise ParseError(
                        f"'{token}' не является степенью принадлежности (число от 0 "
                        "до 1 с не более чем 12 знаками после запятой)",
                        row_line_no,
                    )
                row.append(_degree_to_scaled(token))
            rows.append(row)
        if not rows:
            raise ParseError("в таблице нет ни одной строки степеней", elements_line_no)
        return elements_line_no, elements, rows

    @staticmethod
    def _fits_consequent(table: tuple[int, list[str], list[list[int]]]) -> bool:
        _, elements, rows = table
        return len(rows) == 1 and len(rows[0]) == len(elements)

    @staticmethod
    def _fits_rule(table: tuple[int, list[str], list[list[int]]], y_count: int) -> bool:
        _, elements, rows = table
        return len(rows) == y_count and all(len(row) == len(elements) for row in rows)

    @staticmethod
    def _assign_roles(
        tables: list[tuple[int, list[str], list[list[int]]]],
    ) -> tuple[
        tuple[int, list[str], list[list[int]]], tuple[int, list[str], list[list[int]]]
    ]:
        """Определяет, какая таблица следствие, а какая — правило.

        Роль следствия требует ровно одну строку степеней длиной с элементы
        (элементы второго домена Y). Роль правила — по одной строке на каждый
        элемент Y и по одному столбцу на каждый элемент первого домена X.
        !!! Если подходят оба варианта (обе таблицы 1x1), следствием считается
        первая таблица файла; не подходит ни один вариант — файл некорректен.
        """
        first, second = tables
        first_as_consequent = Parser._fits_consequent(first) and Parser._fits_rule(
            second, len(first[1])
        )
        second_as_consequent = Parser._fits_consequent(second) and Parser._fits_rule(
            first, len(second[1])
        )
        if first_as_consequent:
            return first, second
        if second_as_consequent:
            return second, first
        if Parser._fits_consequent(first):
            consequent, rule = first, second
        elif Parser._fits_consequent(second):
            consequent, rule = second, first
        else:
            raise ParseError(
                "в файле нет таблицы следствия: следствие содержит максимум один "
                "уровень (одну строку степеней по числу элементов)",
                first[0],
            )
        raise ParseError(
            "таблица правила не согласована со следствием: ожидалось "
            f"{len(consequent[1])} строк (по одной на каждый элемент следствия) "
            f"по {len(rule[1])} степеней (по одной на каждый элемент первого домена)",
            rule[0],
        )

    @staticmethod
    def _build_knowledge_base(
        premise_name: str,
        consequent: tuple[int, list[str], list[list[int]]],
        rule: tuple[int, list[str], list[list[int]]],
    ) -> KnowledgeBase:
        """Проверяет согласованность таблиц и строит KnowledgeBase.

        В файле строки матрицы правила отвечают элементам второго домена
        (в порядке заголовка следствия), столбцы — элементам первого домена
        (в порядке заголовка правила). Во внутренней структуре RuleTable
        матрица транспонирована: строка i — элемент X, столбец j — элемент Y.
        Элементы сортируются естественно (в структурах будет y1 y2, даже
        если во входном файле было y2 y1), строки/столбцы и степени
        переставляются вместе с ними.
        """
        _, consequent_elements, consequent_rows = consequent
        rule_line_no, rule_elements, rule_rows = rule

        if len(rule_rows) != len(consequent_elements) or any(
            len(row) != len(rule_elements) for row in rule_rows
        ):
            raise ParseError(
                "таблицы несогласованы: таблица правила должна содержать "
                f"{len(consequent_elements)} строк (по одной на каждый элемент "
                f"следствия) по {len(rule_elements)} степеней (по одной на каждый "
                "элемент первого домена)",
                rule_line_no,
            )

        y_order = sorted(
            range(len(consequent_elements)),
            key=lambda y: natural_key(consequent_elements[y]),
        )
        x_order = sorted(
            range(len(rule_elements)),
            key=lambda x: natural_key(rule_elements[x]),
        )
        y_elements = [consequent_elements[y] for y in y_order]
        x_elements = [rule_elements[x] for x in x_order]
        matrix = [[rule_rows[y][x] for y in y_order] for x in x_order]

        consequent_set = FuzzySet()
        for y in y_order:
            consequent_set.add((consequent_elements[y], consequent_rows[0][y]))

        return KnowledgeBase(
            premise_name, RuleTable(x_elements, y_elements, matrix), consequent_set
        )
