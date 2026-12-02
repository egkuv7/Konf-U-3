"""Спецификация учебной виртуальной машины (Вариант 15).

Модуль содержит опкоды команд, ширины полей и мнемоники
для языка ассемблера УВМ. Все команды имеют размер 5 байт.
"""

OP_LOAD_CONST = 93
OP_READ_MEM = 31
OP_WRITE_MEM = 56
OP_ABS = 65

FIELD_B_WIDTH = 4
FIELD_C_WIDTH_LOAD = 18
FIELD_C_WIDTH_MEM = 16
FIELD_C_WIDTH_ABS = 4

MNEMONICS = {
    "load_const": OP_LOAD_CONST,
    "read_memory": OP_READ_MEM,
    "write_memory": OP_WRITE_MEM,
    "abs": OP_ABS,
}

OPCODE_TO_FIELDS = {
    OP_LOAD_CONST: ("B", "C"),
    OP_READ_MEM: ("B", "C"),
    OP_WRITE_MEM: ("B", "C"),
    OP_ABS: ("B", "C"),
}

FIELD_WIDTHS = {
    OP_LOAD_CONST: {"B": FIELD_B_WIDTH, "C": FIELD_C_WIDTH_LOAD},
    OP_READ_MEM: {"B": FIELD_B_WIDTH, "C": FIELD_C_WIDTH_MEM},
    OP_WRITE_MEM: {"B": FIELD_B_WIDTH, "C": FIELD_C_WIDTH_MEM},
    OP_ABS: {"B": FIELD_B_WIDTH, "C": FIELD_C_WIDTH_ABS},
}
