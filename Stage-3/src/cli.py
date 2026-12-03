"""CLI интерпретатора УВМ, этап 3."""

import argparse
import csv
import sys
from pathlib import Path
from typing import List, Tuple

from interpreter import Interpreter

RANGE_PARTS = 2
def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ, этап 3"
    )
    parser.add_argument(
        "program",
        help="путь к бинарному файлу с программой",
    )
    parser.add_argument(
        "dump",
        help="путь к файлу дампа памяти (CSV)",
    )
    parser.add_argument(
        "range",
        help="диапазон адресов дампа в формате start-end",
    )
    return parser

def parse_range(text: str) -> Tuple[int, int]:
    """Разбирает строку 'start-end' в пару целых чисел."""
    parts = text.split("-")
    if len(parts) != RANGE_PARTS:
        raise ValueError(f"Неверный формат диапазона: {text}")
    try:
        start, end = int(parts[0]), int(parts[1])
    except ValueError as err:
        raise ValueError(
            f"Неверный формат диапазона: {text}"
        ) from err
    if not start <= end:
        raise ValueError(f"Начало больше конца: {text}")
    return start, end


def write_dump(
    path: str, entries: List[Tuple[int, int]]
) -> None:
    """Записывает дамп памяти в CSV-файл."""
    with open(
        path, "w", newline="", encoding="utf-8"
    ) as stream:
        writer = csv.writer(stream)
        writer.writerow(["address", "value"])
        writer.writerows(entries)


def run(args: argparse.Namespace) -> int:
    """Запускает интерпретатор и сохраняет дамп памяти."""
    _check_paths(args.program, args.dump)
    with open(args.program, "rb") as stream:
        program = stream.read()
    start, end = parse_range(args.range)
    interp = Interpreter()
    interp.load(program)
    interp.run()
    entries = interp.memory.dump_range(start, end)
    write_dump(args.dump, entries)
    print(f"Выполнено шагов: {interp.steps}")
    print(
        f"Дамп памяти [{start}, {end}) сохранён: {args.dump}"
    )
    return 0

def _check_paths(source, output):
    """Запрещает совпадение путей программы и дампа."""
    if Path(source).resolve() == Path(output).resolve():
        raise ValueError("Файл дампа совпадает с программой")


def main() -> int:
    """Точка входа интерпретатора."""
    args = build_parser().parse_args()
    try:
        return run(args)
    except (
        FileNotFoundError,
        ValueError,
        IndexError,
        NotImplementedError,
        RuntimeError,
    ) as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
