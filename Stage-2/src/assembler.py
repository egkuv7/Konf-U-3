"""Трансляция текста ассемблера в промежуточное представление."""

from ir import Instruction
from vm_spec import FIELDS, MIN_FIELD_VALUE, MNEMONICS
from yaml_parser import parse_program

ONE_KEY = 1


def _check_value(name, number, width, where):
    """Проверяет попадание значения поля в разрядную сетку."""
    limit = (1 << width) - 1
    if not MIN_FIELD_VALUE <= number <= limit:
        raise ValueError(
            f"{where}: поле {name}={number} вне [0, {limit}]"
        )


def _build_fields(opcode, args, where):
    """Формирует проверенный набор полей одной команды."""
    layout = FIELDS[opcode]
    extra = set(args) - set(layout)
    if extra:
        raise ValueError(f"{where}: лишние поля {sorted(extra)}")
    fields = {}
    for name, (_, width) in layout.items():
        if name not in args:
            raise ValueError(f"{where}: отсутствует поле {name}")
        _check_value(name, args[name], width, where)
        fields[name] = args[name]
    return fields


def _translate_entry(entry, index):
    """Преобразует одну запись YAML в объект Instruction."""
    where = f"Команда {index + 1}"
    if not isinstance(entry, dict) or len(entry) != ONE_KEY:
        raise ValueError(f"{where}: ожидалась одна мнемоника")
    name, args = next(iter(entry.items()))
    if name not in MNEMONICS:
        raise ValueError(f"{where}: неизвестная мнемоника {name}")
    opcode = MNEMONICS[name]
    return Instruction(opcode, _build_fields(opcode, args, where))


def translate(entries):
    """Преобразует список записей YAML в список Instruction."""
    return [
        _translate_entry(entry, index)
        for index, entry in enumerate(entries)
    ]


def load_program(path):
    """Читает YAML-файл и возвращает промежуточное представление."""
    with open(path, "r", encoding="utf-8") as stream:
        text = stream.read()
    return translate(parse_program(text))
