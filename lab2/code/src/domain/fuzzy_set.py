# Лабораторная работа №2 по дисциплине ЛОИС
# Выполнена студентами группы 421702 Бурбасом Дмитрием Юрьевичем и
# Башурой Артемом Олеговичем
#
# Файл структуры данных нечеткого множества и вспомогательных функций для
# работы со степенями принадлежности. Степени хранятся целыми числами в
# масштабе SCALE = 10^12: во входном файле разрешено не более 12 знаков после
# запятой, поэтому любая степень входа представима целым числом
# (степень * SCALE), и все вычисления композиции выполняются точно, без
# погрешностей арифметики с плавающей точкой.
# 08.12.2026
# Источники:
# Блюмин, С. Л. Нечёткая логика: алгебраические основы и приложения /
# С. Л. Блюмин, И. А. Шуйкова, П. В. Сараев, И. В. Черпаков. –
# Липецк : ЛЭГИ, 2002. – 111 с.
#
# Python Software Foundation: The Python Standard Library [Электронный ресурс].
# – Режим доступа: https://docs.python.org/3/library/stdtypes.html. –
# Дата доступа: 08.12.2026.

SCALE = 10 ** 12


def format_degree(value: int) -> str:
    """Переводит степень из целочисленного масштаба в строку без хвостовых нулей."""
    whole, fraction = divmod(value, SCALE)
    if fraction == 0:
        return str(whole)
    return f"{whole}.{f'{fraction:012d}'.rstrip('0')}"


class FuzzySet:
    """Нечеткое множество: словарь вида {элемент: степень принадлежности}."""

    def __init__(self):
        self._fuzzy_dict = {}

    def add(self, item: tuple[str, int]) -> None:
        """Добавляет пару (элемент, степень); степень обязана лежать в [0, SCALE]."""
        element, degree = item
        if not (0 <= degree <= SCALE):
            raise ValueError(
                "Степень принадлежности должна быть в отрезке [0,1] "
                f"(в масштабе [0,{SCALE}] получено {degree})"
            )
        self._fuzzy_dict[element] = degree

    def remove(self, element: str) -> None:
        """Удаляет элемент множества; KeyError, если элемента нет."""
        if element not in self._fuzzy_dict:
            raise KeyError(f"Элемент '{element}' отсутствует в нечётком множестве")
        del self._fuzzy_dict[element]

    def get_membership(self, element: str, default: int = 0) -> int:
        """Возвращает степень элемента или default, если элемента нет в множестве."""
        return self._fuzzy_dict.get(element, default)

    @property
    def membership_pairs(self) -> set[tuple[str, int]]:
        """Множество пар (элемент, степень) — перечисление нечеткого множества."""
        return set(self._fuzzy_dict.items())

    @property
    def elements(self) -> set[str]:
        """Множество элементов носителя."""
        return set(self._fuzzy_dict)
