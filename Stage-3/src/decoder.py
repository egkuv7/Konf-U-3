"""Декодер бинарного представления команд УВМ в IR.

Вариант 15: поле A занимает биты 0—6, поэтому опкод выделяется
маской из семи младших бит. Поля B и C извлекаются по таблице
FIELDS из модуля vm_spec.
"""

from typing import Dict, List

from ir import Instruction
from vm_spec import BYTE_ORDER, CMD_SIZE, FIELDS

OPCODE_WIDTH = 7
OPCODE_MASK = (1 << OPCODE_WIDTH) - 1
NO_REMAINDER = 0


def _extract_fields(value: int, opcode: int) -> Dict[str, int]:
    """Извлекает поля команды по разметке её опкода."""
    fields = {}
    for name, (shift, width) in FIELDS[opcode].items():
        mask = (1 << width) - 1
        fields[name] = (value >> shift) & mask
    return fields


def decode_instruction(data: bytes) -> Instruction:
    """Декодирует пять байт команды в объект Instruction."""
    if len(data) != CMD_SIZE:
        raise ValueError(
            f"Размер команды {len(data)} байт, ожидалось {CMD_SIZE}"
        )
    value = int.from_bytes(data, BYTE_ORDER)
    opcode = value & OPCODE_MASK
    if opcode not in FIELDS:
        raise ValueError(f"Неизвестный опкод: {opcode}")
    return Instruction(opcode, _extract_fields(value, opcode))


def decode_program(data: bytes) -> List[Instruction]:
    """Декодирует бинарную программу в список инструкций."""
    if len(data) % CMD_SIZE != NO_REMAINDER:
        raise ValueError(
            "Размер программы не кратен размеру команды"
        )
    return [
        decode_instruction(data[start:start + CMD_SIZE])
        for start in range(0, len(data), CMD_SIZE)
    ]
