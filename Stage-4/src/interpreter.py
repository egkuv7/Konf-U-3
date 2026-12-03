"""Интерпретатор команд УВМ с арифметико-логическим устройством."""

from alu import apply_unary, to_signed
from decoder import decode_instruction
from ir import Instruction
from memory import Memory
from vm_spec import (
    C_WIDTH_CONST,
    OP_ABS,
    OP_LOAD_CONST,
    OP_READ_MEM,
    OP_WRITE_MEM,
)


class Interpreter:
    """Интерпретатор программ УВМ варианта 15."""

    MAX_STEPS = 100000

    def __init__(self) -> None:
        """Создаёт интерпретатор с пустой памятью."""
        self.memory = Memory()
        self.steps: int = 0

    def load(self, program: bytes) -> None:
        """Загружает программу и сбрасывает счётчик шагов."""
        self.memory.load_program(program)
        self.steps = 0

    def run(self) -> None:
        """Выполняет программу до конца или ошибки."""
        while self.memory.has_instruction():
            self._step()
            self.steps += 1
            if self.steps > self.MAX_STEPS:
                raise RuntimeError(
                    "Превышен лимит шагов выполнения"
                )

    def _step(self) -> None:
        """Выполняет одну команду."""
        data = self.memory.read_instruction()
        instr = decode_instruction(data)
        self._dispatch(instr)

    def _dispatch(self, instr: Instruction) -> None:
        """Диспетчеризация команды по её опкоду."""
        if instr.opcode == OP_LOAD_CONST:
            self._exec_load_const(instr)
        elif instr.opcode == OP_READ_MEM:
            self._exec_read_mem(instr)
        elif instr.opcode == OP_WRITE_MEM:
            self._exec_write_mem(instr)
        elif instr.opcode == OP_ABS:
            self._exec_abs(instr)
        else:
            raise ValueError(
                f"Команда не поддерживается: {instr.describe()}"
            )

    def _exec_load_const(self, instr: Instruction) -> None:
        """Выполняет load_const: регистр[B] = знаковая константа C."""
        b_addr = instr.fields["B"]
        c_code = instr.fields["C"]
        value = to_signed(c_code, C_WIDTH_CONST)
        self.memory.write_register(b_addr, value)

    def _exec_read_mem(self, instr: Instruction) -> None:
        """Выполняет read_memory: регистр[B] = Память[C]."""
        b_addr = instr.fields["B"]
        c_addr = instr.fields["C"]
        value = self.memory.read_data(c_addr)
        self.memory.write_register(b_addr, value)

    def _exec_write_mem(self, instr: Instruction) -> None:
        """Выполняет write_memory: Память[C] = регистр[B]."""
        b_addr = instr.fields["B"]
        c_addr = instr.fields["C"]
        value = self.memory.read_register(b_addr)
        self.memory.write_data(c_addr, value)

    def _exec_abs(self, instr: Instruction) -> None:
        """Выполняет abs: Память[Рег[C]] = abs(Память[Рег[B]])."""
        src_addr = self.memory.read_register(instr.fields["B"])
        dst_addr = self.memory.read_register(instr.fields["C"])
        value = self.memory.read_data(src_addr)
        result = apply_unary(instr.opcode, value)
        self.memory.write_data(dst_addr, result)
