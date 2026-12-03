"""Интерпретатор команд УВМ."""

from decoder import decode_instruction
from ir import Instruction
from memory import Memory
from vm_spec import OP_LOAD_CONST, OP_READ_MEM, OP_WRITE_MEM


class Interpreter:
    """Интерпретатор программ УВМ."""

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
        else:
            raise NotImplementedError(
                f"Команда не реализована: {instr.describe()}"
            )

    def _exec_load_const(self, instr: Instruction) -> None:
        """Выполняет load_const: регистр[B] = C."""
        b_addr = instr.fields["B"]
        c_value = instr.fields["C"]
        self.memory.write_register(b_addr, c_value)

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
