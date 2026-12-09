# Лабораторная работа №2 по дисциплине ЛОИС
# Выполнена студентами группы 421702 Бурбасом Дмитрием Юрьевичем и
# Башурой Артемом Олеговичем
#
# Файл основного цикла программы для ручного тестирования функциональности
# программы: загрузка базы знаний, вывод таблиц следствия и правила, а также
# обратный нечеткий логический вывод.
#
# 04.12.2026
# Источники:
# Questionary: Questionary документация [Электронный ресурс]
# Questionary : документация библиотеки. – Режим доступа:
# https://questionary.readthedocs.io. – Дата доступа: 01.11.2026.

# Python Software Foundation: sys — Системные параметры и функции [Электронный ресурс]
# Python 3 документация : The Python Standard Library. – Режим доступа:
# https://docs.python.org/3/library/sys.html. – Дата доступа: 01.11.2026.
import sys

import questionary
from domain.fuzzy_set import FuzzySet, format_degree
from domain.knowledge_base import KnowledgeBase
from domain.natural_sort import natural_key
from engine.engine import BackwardInferenceEngine
from parser.parser import ParseError, Parser
from questionary import Style
from rich.align import Align
from rich.console import Console
from rich.panel import Panel

STOP_COMMANDS = {"q", "quit", "stop", "exit"}
_T_NORM = "/~\\"
_T_CONORM = "\\~/"


def format_consequent(fs: FuzzySet) -> str:
    """Возвращает табличное представление нечеткого множества.

    Пример:
          y1   y2
         0.9  0.2
    """
    pairs = sorted(fs.membership_pairs, key=lambda p: natural_key(p[0]))
    if not pairs:
        return ""

    elements = [el for el, _ in pairs]
    degrees = [format_degree(d) for _, d in pairs]
    widths = [max(len(el), len(d)) for el, d in zip(elements, degrees)]

    header = "  ".join(el.rjust(w) for el, w in zip(elements, widths))
    row = "  ".join(d.rjust(w) for d, w in zip(degrees, widths))
    return f"{header}\n{row}"


def format_system(kb: KnowledgeBase) -> str:
    """Возвращает текстовое представление системы уравнений ``A ∘ R = B``."""
    rule = kb.rule_table
    conseq = kb.consequent
    name = kb.premise_name
    lines = ["Система уравнений:"]
    for y in rule.y_elements:
        terms = f" {_T_CONORM} ".join(
            f"({format_degree(rule.degree(x, y))} {_T_NORM} {name}({x}))"
            for x in rule.x_elements
        )
        lines.append(f"{terms} = {format_degree(conseq.get_membership(y))}")
    return "\n".join(lines)


def format_blocks(kb: KnowledgeBase, greatest: dict[str, int], blocks) -> str:
    """Возвращает компактную запись множества посылок (объединение блоков)."""
    name = kb.premise_name
    rendered = []
    for block in blocks:
        conditions = []
        for x in kb.rule_table.x_elements:
            bound = format_degree(greatest[x])
            if x in block:
                conditions.append(f"({name}({x})={bound})")
            else:
                conditions.append(f"(0 <= {name}({x}) <= {bound})")
        rendered.append("(" + f" {_T_NORM} ".join(conditions) + ")")
    return f" {_T_CONORM}\n".join(rendered)


def ask_continue() -> bool:
    """Функция для прерывания прямого логического вывода
    через запрос пользователю на продолжение"""
    try:
        cmd = input("Enter - продолжить, q - остановить: ").strip().lower()
    except EOFError:
        return True
    return cmd not in STOP_COMMANDS


console = Console()

custom_style = Style(
    [
        ("qmark", "fg:#00d7af bold"),  # Цвет вопросительного знака
        ("question", "bold"),  # Стиль текста вопроса
        ("answer", "fg:#5fd7ff"),  # Цвет ответа пользователя
        ("pointer", "fg:#00d7af bold"),  # Цвет указателя выбора
        ("highlighted", "fg:#00d7af bold"),  # Цвет выделенного пункта
        ("selected", "fg:#00d7af"),  # Цвет выбранного пункта
    ]
)


class App:
    def __init__(self, kb: KnowledgeBase):
        self.kb = kb
        self.engine = BackwardInferenceEngine(kb)

    def run(self) -> None:
        """Отображает главное меню и обрабатывает выбор пользователя."""

        choices = [
            "1 - Загрузка нового файла базы знаний",
            "2 - Вывод таблицы следствия",
            "3 - Вывод таблицы правила",
            "4 - Обратный нечеткий логический вывод",
            "5 - Выход",
        ]

        while True:
            console.clear()

            title_panel = Panel(
                Align.center("[bold cyan]Меню программы[/bold cyan]"),
                border_style="bright_blue",
                padding=(1, 2),
            )
            console.print(title_panel)
            console.print()

            action = questionary.select(
                "Выберите действие:",
                choices=choices,
                style=custom_style,
                use_shortcuts=True,
            ).ask()

            if action is None:
                console.print("\n[yellow]Выход из программы.[/yellow]")
                sys.exit(0)

            if action.startswith("1"):
                console.print("[green]Вы выбрали:[/green] Ввод имени нового файла")
                new_file_name = questionary.text("Введите имя файла:").ask()
                try:
                    self.kb = Parser.process_knowledge_base(new_file_name)
                except Exception as error:
                    console.print(f"[red]Ошибка: {error}[/red]")
                else:
                    self.engine = BackwardInferenceEngine(self.kb)
                    console.print("[green]Успешно[/green]")

            elif action.startswith("2"):
                console.print("[green]Вы выбрали:[/green] Вывод таблицы следствия")
                console.print(format_consequent(self.kb.consequent))

            elif action.startswith("3"):
                console.print("[green]Вы выбрали:[/green] Вывод таблицы правила")
                console.print(self.kb.rule_table.format_matrix())

            elif action.startswith("4"):
                console.print(
                    "[green]Вы выбрали:[/green] Обратный нечеткий логический вывод"
                )
                console.print(format_system(self.kb))
                result = self.engine.solve()
                if result is None:
                    console.print("[yellow]Система несовместна: решений нет[/yellow]")
                else:
                    greatest, covers, minimized = result
                    console.print("Найденные решения (множество посылок):")
                    console.print(format_blocks(self.kb, greatest, covers))
                    console.print()
                    console.print("Множество посылок после минимизации:")
                    console.print(format_blocks(self.kb, greatest, minimized))
            elif action.startswith("5"):
                console.print(
                    "[bold yellow]Выход из программы. До свидания![/bold yellow]"
                )
                sys.exit(0)

            # Пауза перед возвратом в меню: иначе console.clear() в начале
            # следующей итерации сотрёт только что выведенный результат.
            if not ask_continue():
                console.print("\n[yellow]Выход из программы.[/yellow]")
                sys.exit(0)


if __name__ == "__main__":
    app = App(Parser.process_knowledge_base("source/example4.txt"))
    try:
        app.run()
    except KeyboardInterrupt:
        console.print("\n[yellow]Программа прервана пользователем.[/yellow]")
        sys.exit(0)
