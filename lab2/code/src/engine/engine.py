# Лабораторная работа №2 по дисциплине ЛОИС
# Выполнена студентами группы 421702 Бурбасом Дмитрием Юрьевичем
#
# Файл обратного нечеткого логического вывода (вариант 3): решение системы
# нечетких уравнений A o R = B с t-нормой граничного произведения.
# 04.12.2026
# Источники:
# Черпаков, И. В. Постановка задачи решения нечетких реляционных уравнений и
# программная реализация решений уравнений простейшего типа / И. В. Черпаков //
# ЭФО: Экономика. Финансы. Общество. – 2023. – № 3 (7). – С. 100–123. –
# DOI: 10.24412/2782-4845-2023-7-100-123. –
# URL: https://cyberleninka.ru/article/n/postanovka-zadachi-resheniya-nechetkih-
# relyatsionnyh-uravneniy-i-programmnaya-realizatsiya-resheniy-uravneniy-prosteyshego-tipa
# (дата обращения: 09.12.2026).
#
# Блюмин, С. Л. Нечёткая логика: алгебраические основы и приложения /
# С. Л. Блюмин, И. А. Шуйкова, П. В. Сараев, И. В. Черпаков. –
# Липецк : ЛЭГИ, 2002. – 111 с.
#
# Python Software Foundation: itertools — Functions creating iterators
# [Электронный ресурс]. – Режим доступа:
# https://docs.python.org/3/library/itertools.html. – Дата доступа: 02.12.2026.


from itertools import product

from domain.fuzzy_set import FuzzySet
from domain.knowledge_base import KnowledgeBase
from domain.rule_table import RuleTable
from engine.operations import bounded_product_t_norm, lukasevich_implication


class BackwardInferenceEngine:
    """Решение системы ``A ∘ R = B`` по правилу ``R`` и следствию ``B``.

    Композиция варианта 3: ``(A ∘ R)(y) = max_x max(0, A(x) + R(x,y) - 1)``.

    :param kb: база знаний с правилом, следствием и именем предиката посылки
    :type kb: KnowledgeBase
    """

    def __init__(self, kb: KnowledgeBase):
        self._kb = kb
        self._rule = kb.rule_table
        self._conseq = kb.consequent

    @staticmethod
    def _get_upper_bounds(rule: RuleTable, conseq: FuzzySet) -> dict[str, int]:
        """Наибольшее решение ``A*(x) = min_y I_L(R(x,y), B(y))``.

        :param rule: таблица правила — нечёткое бинарное отношение ``R``
        :type rule: RuleTable
        :param conseq: следствие ``B``
        :type conseq: FuzzySet
        :return: степени ``A*`` в масштабе ``SCALE`` по элементам ``X``
        :rtype: dict[str, int]
        """
        x_elements = rule.x_elements
        y_elements = rule.y_elements
        return {
            x: min(
                lukasevich_implication(rule.degree(x, y), conseq.get_membership(y))
                for y in y_elements
            )
            for x in x_elements
        }

    @staticmethod
    def _minimize(covers) -> list[frozenset[str]]:
        """Удаляет избыточные покрытия (надмножества других покрытий).

        :param covers: покрытия — множества прижатых элементов ``X``
        :type covers: collections.abc.Iterable[frozenset[str]]
        :return: включительно-минимальные покрытия
        :rtype: list[frozenset[str]]
        """
        return [s for s in covers if not any(t < s for t in covers)]

    def solve(self):
        """Находит все посылки ``A``, для которых ``A ∘ R = B``.

        Для каждого ``y`` с ``B(y) > 0`` собираются элементы
        ``x`` с ``T(A*(x), R(x,y)) = B(y)``.

        :return: ``None`` при несовместной системе, иначе кортеж
            ``(greatest, covers, minimized)``: наибольшее решение, все
            покрытия и минимальные покрытия в каноническом порядке
        :rtype: tuple[dict[str, int], list[frozenset[str]], list[frozenset[str]]] | None
        """
        greatest = BackwardInferenceEngine._get_upper_bounds(self._rule, self._conseq)
        candidates = []
        for y in self._rule.y_elements:
            degree = self._conseq.get_membership(y)
            if degree > 0:
                vars = [
                    x
                    for x in self._rule.x_elements
                    if bounded_product_t_norm(greatest[x], self._rule.degree(x, y))
                    == degree
                ]
                if not vars:
                    return None
                candidates.append(vars)
        covers: set = {frozenset(c) for c in product(*candidates)}
        minimized = BackwardInferenceEngine._minimize(covers)
        order = {x: i for i, x in enumerate(self._rule.x_elements)}
        key = lambda cover: tuple(sorted(order[x] for x in cover))
        return (greatest, sorted(covers, key=key), sorted(minimized, key=key))
