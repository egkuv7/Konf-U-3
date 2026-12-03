"""Спецификация учебной виртуальной машины, вариант 15."""

OP_LOAD_CONST = 93
OP_READ_MEM = 31
OP_WRITE_MEM = 56
OP_ABS = 65

CMD_SIZE = 5
BYTE_ORDER = "little"

FIELD_B_SHIFT = 7
FIELD_B_WIDTH = 4
FIELD_C_SHIFT = 11

C_WIDTH_CONST = 18
C_WIDTH_ADDR = 16
C_WIDTH_REG = 4

MIN_FIELD_VALUE = 0

OPCODES = {
    OP_LOAD_CONST: "load_const",
    OP_READ_MEM: "read_memory",
    OP_WRITE_MEM: "write_memory",
    OP_ABS: "abs",
}

FIELDS = {
    OP_LOAD_CONST: {
        "B": (FIELD_B_SHIFT, FIELD_B_WIDTH),
        "C": (FIELD_C_SHIFT, C_WIDTH_CONST),
    },
    OP_READ_MEM: {
        "B": (FIELD_B_SHIFT, FIELD_B_WIDTH),
        "C": (FIELD_C_SHIFT, C_WIDTH_ADDR),
    },
    OP_WRITE_MEM: {
        "B": (FIELD_B_SHIFT, FIELD_B_WIDTH),
        "C": (FIELD_C_SHIFT, C_WIDTH_ADDR),
    },
    OP_ABS: {
        "B": (FIELD_B_SHIFT, FIELD_B_WIDTH),
        "C": (FIELD_C_SHIFT, C_WIDTH_REG),
    },
}
