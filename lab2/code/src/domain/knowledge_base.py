# Лабораторная работа №2 по дисциплине ЛОИС
# Выполнена студентами группы 421702 Бурбасом Дмитрием Юрьевичем и
# Башурой Артемом Олеговичем
#
# Файл структуры данных базы знаний ЛР2. В отличие от ЛР1 база хранит не
# списки фактов и правил, а одну пару «правило — следствие»: правило задано
# матрицей нечеткого бинарного отношения, следствие — унарным нечетким
# предикатом над вторым доменом.
# 08.12.2026
# Источники:
# Голенков, В. В. Логические основы интеллектуальных систем. Практикум /
# В. В. Голенков [и др.]. – Минск : БГУИР, 2011.

from domain.fuzzy_set import FuzzySet
from domain.rule_table import RuleTable


class KnowledgeBase:
    """База знаний: имя предиката посылки, таблица правила и следствие."""

    def __init__(self, premise_name: str, rule_table: RuleTable, consequent: FuzzySet):
        self._premise_name = premise_name
        self._rule_table = rule_table
        self._consequent = consequent

    @property
    def premise_name(self) -> str:
        """Имя предиката посылки из заголовка файла."""
        return self._premise_name

    @property
    def rule_table(self) -> RuleTable:
        """Таблица правила — нечеткое бинарное отношение между доменами."""
        return self._rule_table

    @property
    def consequent(self) -> FuzzySet:
        """Следствие — унарный нечеткий предикат над вторым доменом."""
        return self._consequent
