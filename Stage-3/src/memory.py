"""Модель памяти УВМ с разделённой памятью команд и данных."""

from typing import List, Tuple

from vm_spec import CMD_SIZE


class Memory:
    """Память УВМ: отдельные память команд, память данных и регистры."""

    DEFAULT_MEMORY_SIZE = 1024
    DEFAULT_REGISTER_COUNT = 16

    def __init__(self) -> None:
        """Создаёт пустую модель памяти."""
        self.program: bytes = b""
        self.data: List[int] = [0] * self.DEFAULT_MEMORY_SIZE
        self.registers: List[int] = [0] * self.DEFAULT_REGISTER_COUNT
        self.pc: int = 0

    def load_program(self, program: bytes) -> None:
        """Загружает программу в память команд и сбрасывает PC."""
        self.program = program
        self.pc = 0

    def read_instruction(self) -> bytes:
        """Читает текущую команду и сдвигает счётчик команд."""
        end = self.pc + CMD_SIZE
        if end > len(self.program):
            raise IndexError("Конец программы")
        chunk = self.program[self.pc:end]
        self.pc = end
        return chunk

    def has_instruction(self) -> bool:
        """Проверяет, есть ли ещё команды для выполнения."""
        return self.pc + CMD_SIZE <= len(self.program)

    def read_data(self, address: int) -> int:
        """Читает значение из памяти данных."""
        self._check_data_address(address)
        return self.data[address]

    def write_data(self, address: int, value: int) -> None:
        """Записывает значение в память данных."""
        self._check_data_address(address)
        self.data[address] = value

    def read_register(self, index: int) -> int:
        """Читает значение регистра."""
        self._check_register_index(index)
        return self.registers[index]

    def write_register(self, index: int, value: int) -> None:
        """Записывает значение в регистр."""
        self._check_register_index(index)
        self.registers[index] = value

    def _check_data_address(self, address: int) -> None:
        """Проверяет, что адрес памяти данных корректен."""
        if not 0 <= address < len(self.data):
            raise IndexError(
                f"Адрес памяти вне диапазона: {address}"
            )

    def _check_register_index(self, index: int) -> None:
        """Проверяет, что индекс регистра корректен."""
        if not 0 <= index < len(self.registers):
            raise IndexError(
                f"Индекс регистра вне диапазона: {index}"
            )

    def dump_range(
        self, start: int, end: int
    ) -> List[Tuple[int, int]]:
        """Возвращает пары (адрес, значение) для [start, end)."""
        self._check_data_address(start)
        if end > start:
            self._check_data_address(end - 1)
        return [
            (addr, self.data[addr]) for addr in range(start, end)
        ]
