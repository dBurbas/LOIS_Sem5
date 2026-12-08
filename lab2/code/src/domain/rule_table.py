# Лабораторная работа №2 по дисциплине ЛОИС
# Выполнена студентами группы 421702 Бурбасом Дмитрием Юрьевичем и
# Башурой Артемом Олеговичем
#
# Файл структуры данных таблицы правила — нечеткого бинарного отношения
# R на декартовом произведении доменов X × Y, заданного матрицей степеней.
# 08.12.2026
# Источники:
# Блюмин, С. Л. Нечёткая логика: алгебраические основы и приложения /
# С. Л. Блюмин, И. А. Шуйкова, П. В. Сараев, И. В. Черпаков. –
# Липецк : ЛЭГИ, 2002. – 111 с.

from domain.fuzzy_set import SCALE, FuzzySet, format_degree


class RuleTable:
    """Таблица правила — нечеткое бинарное отношение R ⊆ X × Y.

    x_elements — элементы первого домена (посылка), y_elements — элементы
    второго домена (следствие); оба списка отсортированы естественно
    (x1, x2, ..., x10). degrees[i][j] — степень R(x_i, y_j) в масштабе SCALE:
    строка i отвечает элементу посылки, столбец j — элементу следствия.
    """

    def __init__(
        self, x_elements: list[str], y_elements: list[str], degrees: list[list[int]]
    ):
        self._x_elements = list(x_elements)
        self._y_elements = list(y_elements)
        self._degrees = [list(row) for row in degrees]
        self._x_index = {element: i for i, element in enumerate(self._x_elements)}
        self._y_index = {element: j for j, element in enumerate(self._y_elements)}

    @property
    def x_elements(self) -> list[str]:
        """Элементы первого домена в отсортированном порядке."""
        return list(self._x_elements)

    @property
    def y_elements(self) -> list[str]:
        """Элементы второго домена в отсортированном порядке."""
        return list(self._y_elements)

    def degree(self, x_element: str, y_element: str) -> int:
        """Возвращает степень принадлежности пары (x_element, y_element) отношению R."""
        return self._degrees[self._x_index[x_element]][self._y_index[y_element]]

    def composition(self, premise: FuzzySet) -> FuzzySet:
        """Прямая композиция A∘R: (A∘R)(y_j) = max_i max(0, a_i + r_ij − 1).

        Используется для контроля найденных решений обратного вывода:
        подстановка варианта посылки обязана дать заданное следствие.
        Все операции целочисленные, поэтому результат вычисляется точно.
        """
        result = FuzzySet()
        for y_element in self._y_elements:
            j = self._y_index[y_element]
            best = 0
            for x_element in self._x_elements:
                term = (
                    premise.get_membership(x_element)
                    + self._degrees[self._x_index[x_element]][j]
                    - SCALE
                )
                best = max(best, term)
            result.add((y_element, best))
        return result

    def format_matrix(self) -> str:
        """Текстовое представление матрицы для вывода в консоль.

        Столбцы подписаны элементами первого домена, строки — элементами
        второго; ширина колонок выравнивается по самому длинному значению.
        """
        cells = [
            [format_degree(self.degree(x, y)) for x in self._x_elements]
            for y in self._y_elements
        ]
        column_widths = [
            max([len(x)] + [len(row[j]) for row in cells])
            for j, x in enumerate(self._x_elements)
        ]
        y_width = max(len(y) for y in self._y_elements)
        lines = [
            " " * (y_width + 2)
            + "  ".join(x.rjust(w) for x, w in zip(self._x_elements, column_widths))
        ]
        for y, row in zip(self._y_elements, cells):
            lines.append(
                y.rjust(y_width)
                + "  "
                + "  ".join(value.rjust(w) for value, w in zip(row, column_widths))
            )
        return "\n".join(lines)
