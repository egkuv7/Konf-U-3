"""Транслятор промежуточного представления в машинный код УВМ.

Команда собирается как A | (B << 7) | (C << 11) и записывается
пятью байтами в порядке little-endian.
"""

from ir import Instruction
from vm_spec import BYTE_ORDER, CMD_SIZE, FIELDS


def pack_instruction(instr: Instruction) -> int:
    """Собирает целочисленное представление команды из её полей."""
    layout = FIELDS[instr.opcode]
    value = instr.opcode
    for name, number in instr.fields.items():
        shift = layout[name][0]
        value |= number << shift
    return value


def encode_instruction(instr: Instruction) -> bytes:
    """Кодирует одну команду в двоичное представление."""
    return pack_instruction(instr).to_bytes(CMD_SIZE, BYTE_ORDER)


def encode_program(program: list) -> bytes:
    """Кодирует всю программу в последовательность байт."""
    return b"".join(encode_instruction(instr) for instr in program)


def format_bytes(data: bytes) -> str:
    """Форматирует байты в виде теста из спецификации УВМ."""
    return ", ".join(f"0x{byte:02X}" for byte in data)
