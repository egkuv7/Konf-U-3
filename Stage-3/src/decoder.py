"""Декодер бинарного представления команд УВМ в IR."""

from ir import Instruction
from vm_spec import CMD_SIZE, FIELDS


def decode_instruction(data: bytes) -> Instruction:
    """Декодирует пять байт команды в объект Instruction."""
    value = int.from_bytes(data, "little")
    opcode = value & 0x7F
    if opcode not in FIELDS:
        raise ValueError(f"Неизвестный опкод: {opcode}")
    fields = {}
    for name, (shift, width) in FIELDS[opcode].items():
        mask = (1 << width) - 1
        fields[name] = (value >> shift) & mask
    return Instruction(opcode=opcode, fields=fields)


def decode_program(data: bytes) -> list:
    """Декодирует всю бинарную программу в список инструкций."""
    if len(data) % CMD_SIZE != 0:
        raise ValueError(
            "Размер программы не кратен размеру команды"
        )
    program = []
    for i in range(0, len(data), CMD_SIZE):
        program.append(decode_instruction(data[i:i + CMD_SIZE]))
    return program
