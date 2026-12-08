# Лабораторная работа №2 по дисциплине ЛОИС
# Выполнена студентами группы 421702 Бурбасом Дмитрием Юрьевичем и
# Башурой Артемом Олеговичем
#
# Файл функции естественной сортировки имён элементов доменов. Цифровые
# фрагменты имени сравниваются как числа, поэтому 'y2' < 'y10': даже если
# пользователь ввел 'y10 y2 y1', в структурах данные будут храниться и
# выводиться в порядке y1, y2, y10.
# 08.12.2026
# Источники:
# Python Software Foundation: re — Regular expression operations
# [Электронный ресурс]. – Режим доступа:
# https://docs.python.org/3/library/re.html. – Дата доступа: 08.12.2026.

import re

_NAME_FRAGMENTS = re.compile(r"\d+|\D+")


def natural_key(name: str) -> list[tuple[int, int, str]]:
    """Строит ключ естественной сортировки для имени элемента."""
    fragments = _NAME_FRAGMENTS.findall(name)
    return [
        (0, int(fragment), "") if fragment.isdigit() else (1, 0, fragment.lower())
        for fragment in fragments
    ]
