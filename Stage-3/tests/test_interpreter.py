"""Тесты интерпретатора УВМ.

PROGRAM_BYTES — машинный код программы tests/test_program.yaml:
пять пар load_const/write_memory записывают значения 100, 200, 300,
400, 500 по адресам 0—4, затем пять пар read_memory/write_memory
копируют их в адреса 10—14. Всего 20 команд по 5 байт.
"""

import csv
import io
import sys
import unittest
from argparse import Namespace
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cli import main, run
from decoder import decode_instruction, decode_program
from interpreter import Interpreter
from memory import Memory

PROGRAM_BYTES = (
    b"\x5d\x20\x03\x00\x00"
    b"\x38\x00\x00\x00\x00"
    b"\x5d\x40\x06\x00\x00"
    b"\x38\x08\x00\x00\x00"
    b"\x5d\x60\x09\x00\x00"
    b"\x38\x10\x00\x00\x00"
    b"\x5d\x80\x0c\x00\x00"
    b"\x38\x18\x00\x00\x00"
    b"\x5d\xa0\x0f\x00\x00"
    b"\x38\x20\x00\x00\x00"
    b"\x9f\x00\x00\x00\x00"
    b"\xb8\x50\x00\x00\x00"
    b"\x9f\x08\x00\x00\x00"
    b"\xb8\x58\x00\x00\x00"
    b"\x9f\x10\x00\x00\x00"
    b"\xb8\x60\x00\x00\x00"
    b"\x9f\x18\x00\x00\x00"
    b"\xb8\x68\x00\x00\x00"
    b"\x9f\x20\x00\x00\x00"
    b"\xb8\x70\x00\x00\x00"
)

EXPECTED = [100, 200, 300, 400, 500]
EXPECTED_STEPS = 20
EXIT_OK = 0
EXIT_ERROR = 1
SRC_START = 0
DST_START = 10
VECTOR_LEN = 5
DATA_ADDRESS = 5
DATA_VALUE = 42
REG_INDEX = 3
REG_VALUE = 77
BAD_ADDRESS = 9999
BAD_INDEX = 999
GOOD_RANGE = "0-15"
BAD_RANGE = "5-2"
CSV_HEADER = ["address", "value"]


class MemoryTestCase(unittest.TestCase):
    """Проверка модели памяти УВМ."""

    def test_read_write_data(self):
        """Запись и чтение из памяти данных."""
        memory = Memory()
        memory.write_data(DATA_ADDRESS, DATA_VALUE)
        self.assertEqual(memory.read_data(DATA_ADDRESS), DATA_VALUE)

    def test_read_write_register(self):
        """Запись и чтение регистра."""
        memory = Memory()
        memory.write_register(REG_INDEX, REG_VALUE)
        self.assertEqual(memory.read_register(REG_INDEX), REG_VALUE)

    def test_invalid_data_address(self):
        """Неверный адрес памяти вызывает IndexError."""
        memory = Memory()
        with self.assertRaises(IndexError):
            memory.read_data(BAD_ADDRESS)

    def test_invalid_register_index(self):
        """Неверный индекс регистра вызывает IndexError."""
        memory = Memory()
        with self.assertRaises(IndexError):
            memory.write_register(BAD_INDEX, DATA_VALUE)

    def test_truncated_program(self):
        """Программа с обрывом команды отклоняется."""
        memory = Memory()
        with self.assertRaises(ValueError):
            memory.load_program(PROGRAM_BYTES[:-1])

    def test_read_after_end(self):
        """Чтение за концом программы вызывает IndexError."""
        memory = Memory()
        memory.load_program(b"")
        with self.assertRaises(IndexError):
            memory.read_instruction()

    def test_dump_range_reversed(self):
        """Конец диапазона меньше начала отклоняется."""
        memory = Memory()
        with self.assertRaises(ValueError):
            memory.dump_range(DST_START, SRC_START)

    def test_dump_range_beyond_memory(self):
        """Конец диапазона за пределами памяти отклоняется."""
        memory = Memory()
        limit = memory.DEFAULT_MEMORY_SIZE + 1
        with self.assertRaises(IndexError):
            memory.dump_range(SRC_START, limit)


class InterpreterTestCase(unittest.TestCase):
    """Проверка интерпретатора программ УВМ."""

    def test_copy_array(self):
        """Программа корректно копирует массив."""
        interp = Interpreter()
        interp.load(PROGRAM_BYTES)
        interp.run()
        src = [
            interp.memory.read_data(SRC_START + i)
            for i in range(VECTOR_LEN)
        ]
        dst = [
            interp.memory.read_data(DST_START + i)
            for i in range(VECTOR_LEN)
        ]
        self.assertEqual(src, EXPECTED)
        self.assertEqual(dst, EXPECTED)
        self.assertEqual(interp.steps, EXPECTED_STEPS)

    def test_dump_range(self):
        """Дамп возвращает корректные пары адрес-значение."""
        interp = Interpreter()
        interp.load(PROGRAM_BYTES)
        interp.run()
        expected = [
            (DST_START + i, value)
            for i, value in enumerate(EXPECTED)
        ]
        dump = interp.memory.dump_range(
            DST_START, DST_START + VECTOR_LEN
        )
        self.assertEqual(dump, expected)


class DecoderTestCase(unittest.TestCase):
    """Проверка декодера бинарного представления."""

    def test_program_length(self):
        """Число декодированных команд равно числу шагов."""
        program = decode_program(PROGRAM_BYTES)
        self.assertEqual(len(program), EXPECTED_STEPS)

    def test_short_instruction(self):
        """Команда короче пяти байт отклоняется."""
        with self.assertRaises(ValueError):
            decode_instruction(PROGRAM_BYTES[:2])

    def test_truncated_program(self):
        """Программа с обрывом команды отклоняется."""
        with self.assertRaises(ValueError):
            decode_program(PROGRAM_BYTES[:-1])


class CliTestCase(unittest.TestCase):
    """Проверка CLI интерпретатора."""

    def setUp(self):
        """Готовит временный каталог с программой и дампом."""
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        base = Path(folder.name)
        self.program_path = base / "program.bin"
        self.dump_path = base / "dump.csv"
        self.program_path.write_bytes(PROGRAM_BYTES)

    def _make_args(self, text):
        """Собирает аргументы CLI для заданного диапазона."""
        return Namespace(
            program=str(self.program_path),
            dump=str(self.dump_path),
            range=text,
        )

    def test_cli_produces_csv(self):
        """CLI создаёт корректный CSV-дамп."""
        with redirect_stdout(io.StringIO()):
            code = run(self._make_args(GOOD_RANGE))
        self.assertEqual(code, EXIT_OK)
        with open(self.dump_path, encoding="utf-8") as stream:
            rows = list(csv.reader(stream))
        self.assertEqual(rows[0], CSV_HEADER)
        values = {int(row[0]): int(row[1]) for row in rows[1:]}
        for i, value in enumerate(EXPECTED):
            self.assertEqual(values[SRC_START + i], value)
            self.assertEqual(values[DST_START + i], value)

    def test_cli_invalid_range(self):
        """Неверный диапазон приводит к отказу с ValueError."""
        with self.assertRaises(ValueError):
            run(self._make_args(BAD_RANGE))

    def test_cli_exit_code(self):
        """Код возврата CLI равен 1 при неверном диапазоне."""
        argv = [
            "cli.py",
            str(self.program_path),
            str(self.dump_path),
            BAD_RANGE,
        ]
        with patch.object(sys, "argv", argv):
            with redirect_stderr(io.StringIO()):
                self.assertEqual(main(), EXIT_ERROR)

    def test_same_path_guard(self):
        """Совпадение путей программы и дампа запрещено."""
        args = Namespace(
            program=str(self.program_path),
            dump=str(self.program_path),
            range=GOOD_RANGE,
        )
        with self.assertRaises(ValueError):
            run(args)


if __name__ == "__main__":
    unittest.main()
