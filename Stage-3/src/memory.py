"""Модель памяти УВМ с разделённой памятью команд и данных.

Память команд — неизменяемая последовательность байт, память данных
и регистры — списки целых чисел. Счётчик команд pc задаёт смещение
в памяти команд и не связан с адресами памяти данных.
"""

from typing import List, Tuple

from vm_spec import CMD_SIZE

MIN_ADDRESS = 0
NO_REMAINDER = 0


class Memory:
    """Память УВМ: память команд, память данных и регистры."""

    DEFAULT_MEMORY_SIZE = 1024
    DEFAULT_REGISTER_COUNT = 16

    def __init__(self) -> None:
        """Создаёт модель памяти с обнулёнными данными и регистрами."""
        self.program: bytes = b""
        self.data: List[int] = [0] * self.DEFAULT_MEMORY_SIZE
        self.registers: List[int] = [0] * self.DEFAULT_REGISTER_COUNT
        self.pc: int = 0

    def load_program(self, program: bytes) -> None:
        """Загружает программу в память команд и сбрасывает pc."""
        if len(program) % CMD_SIZE != NO_REMAINDER:
            raise ValueError(
                "Размер программы не кратен размеру команды"
            )
        self.program = program
        self.pc = 0

    def has_instruction(self) -> bool:
        """Проверяет, осталась ли целая команда для выполнения."""
        return self.pc + CMD_SIZE <= len(self.program)

    def read_instruction(self) -> bytes:
        """Читает текущую команду и сдвигает счётчик команд."""
        if not self.has_instruction():
            raise IndexError("Конец программы")
        start = self.pc
        self.pc = start + CMD_SIZE
        return self.program[start:self.pc]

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

    def dump_range(self, start: int, end: int) -> List[Tuple[int, int]]:
        """Возвращает пары (адрес, значение) для [start, end)."""
        self._check_data_address(start)
        self._check_range_end(start, end)
        return [
            (addr, self.data[addr]) for addr in range(start, end)
        ]

    def _check_data_address(self, address: int) -> None:
        """Проверяет, что адрес памяти данных корректен."""
        if not MIN_ADDRESS <= address < len(self.data):
            raise IndexError(
                f"Адрес памяти вне диапазона: {address}"
            )

    def _check_register_index(self, index: int) -> None:
        """Проверяет, что индекс регистра корректен."""
        if not MIN_ADDRESS <= index < len(self.registers):
            raise IndexError(
                f"Индекс регистра вне диапазона: {index}"
            )

    def _check_range_end(self, start: int, end: int) -> None:
        """Проверяет правую границу полуинтервала дампа."""
        if end < start:
            raise ValueError(
                f"Конец диапазона меньше начала: {end}"
            )
        if end > len(self.data):
            raise IndexError(
                f"Конец диапазона вне памяти: {end}"
            )
