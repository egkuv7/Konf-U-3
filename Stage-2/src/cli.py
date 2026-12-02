"""CLI этапа 2: формирование машинного кода УВМ варианта 15."""

import argparse
import sys

from assembler import load_program
from encoder import encode_instruction, encode_program, format_bytes


def build_parser():
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Ассемблер УВМ, этап 2: машинный код"
    )
    parser.add_argument("source", help="исходный YAML-файл")
    parser.add_argument("output", help="двоичный файл результата")
    parser.add_argument(
        "--test",
        action="store_true",
        help="вывести байты команд как в спецификации УВМ",
    )
    return parser


def write_binary(path, data):
    """Записывает машинный код в двоичный файл."""
    with open(path, "wb") as stream:
        stream.write(data)


def print_test_report(program):
    """Выводит поля и байтовое представление каждой команды."""
    print("Машинный код по командам:")
    for instr in program:
        code = format_bytes(encode_instruction(instr))
        print(f"{instr.describe()} -> {code}")


def run(args):
    """Выполняет ассемблирование и запись двоичного файла."""
    program = load_program(args.source)
    code = encode_program(program)
    write_binary(args.output, code)
    print(f"Ассемблировано команд: {len(program)}")
    print(f"Размер машинного кода: {len(code)} байт")
    if args.test:
        print_test_report(program)
    return 0


def main():
    """Точка входа приложения этапа 2."""
    args = build_parser().parse_args()
    try:
        return run(args)
    except (OSError, ValueError) as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
