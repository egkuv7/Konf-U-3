"""CLI-приложение ассемблера УВМ (Вариант 15).

Модуль реализует разбор программы в YAML-формате
и трансляцию её в промежуточное представление.
"""

import argparse
import sys
from typing import List

from ir import Instruction
from vm_spec import (
    FIELD_WIDTHS,
    MNEMONICS,
    OPCODE_TO_FIELDS,
)
from yaml_parser import parse_yaml


MIN_FIELD_VALUE = 0
EXPECTED_KEYS_COUNT = 1


def _max_value(width: int) -> int:
    """Возвращает максимальное значение поля по ширине."""
    return (1 << width) - 1


def _read_source(path: str) -> str:
    """Читает содержимое исходного файла."""
    with open(path, "r", encoding="utf-8") as file:
        return file.read()


def _check_range(
    value: int,
    width: int,
    name: str,
    index: int,
) -> None:
    """Проверяет, что значение в допустимом диапазоне."""
    max_val = _max_value(width)
    if value < MIN_FIELD_VALUE:
        raise ValueError(
            f"Строка {index}: поле '{name}' "
            f"отрицательно ({value})"
        )
    if value > max_val:
        raise ValueError(
            f"Строка {index}: поле '{name}' "
            f"больше {max_val}"
        )


def _validate_fields(
    args: dict,
    opcode: int,
    index: int,
) -> dict:
    """Проверяет и возвращает значения полей команды."""
    expected = OPCODE_TO_FIELDS[opcode]
    widths = FIELD_WIDTHS[opcode]
    fields = {}
    for name in expected:
        if name not in args:
            raise ValueError(
                f"Строка {index}: отсутствует "
                f"поле '{name}'"
            )
        value = args[name]
        if not isinstance(value, int):
            raise ValueError(
                f"Строка {index}: поле '{name}' "
                f"должно быть целым числом"
            )
        _check_range(value, widths[name], name, index)
        fields[name] = value
    return fields


def _build_instruction(entry: dict, index: int) -> Instruction:
    """Создаёт Instruction из словаря YAML."""
    keys = list(entry.keys())
    if len(keys) != EXPECTED_KEYS_COUNT:
        raise ValueError(
            f"Строка {index}: ожидался "
            f"один ключ, получено {len(keys)}"
        )
    mnemonic = keys[0]
    if mnemonic not in MNEMONICS:
        raise ValueError(
            f"Строка {index}: неизвестная "
            f"мнемоника '{mnemonic}'"
        )
    opcode = MNEMONICS[mnemonic]
    args = entry[mnemonic]
    if not isinstance(args, dict):
        raise ValueError(
            f"Строка {index}: аргументы "
            f"должны быть словарём"
        )
    fields = _validate_fields(args, opcode, index)
    return Instruction(opcode=opcode, fields=fields)


def translate(source: str) -> List[Instruction]:
    """Транслирует YAML-текст в список Instruction."""
    data = parse_yaml(source)
    if not isinstance(data, list):
        raise ValueError("YAML должен содержать список")
    program: List[Instruction] = []
    for idx, entry in enumerate(data):
        if not isinstance(entry, dict):
            raise ValueError(
                f"Строка {idx}: ожидался словарь"
            )
        program.append(_build_instruction(entry, idx))
    return program


def format_program(program: List[Instruction]) -> str:
    """Форматирует программу в стиле тестов спецификации."""
    lines = [instr.format_fields() for instr in program]
    return "\n".join(lines)


def _build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Ассемблер УВМ (Вариант 15)"
    )
    parser.add_argument(
        "source",
        help="Путь к исходному YAML-файлу",
    )
    parser.add_argument(
        "output",
        help="Путь к бинарному файлу-результату",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Режим тестирования",
    )
    return parser


def _run(args: argparse.Namespace) -> int:
    """Выполняет основную логику ассемблера."""
    source = _read_source(args.source)
    program = translate(source)
    if args.test:
        print("=== Промежуточное представление ===")
        print(format_program(program))
        total = len(program)
        print(f"=== Всего команд: {total} ===")
    count = len(program)
    print(f"Ассемблирование завершено. Команд: {count}.")
    return 0


def main() -> int:
    """Точка входа CLI-приложения."""
    parser = _build_parser()
    args = parser.parse_args()
    try:
        return _run(args)
    except (ValueError, FileNotFoundError) as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
