"""Тесты интерпретатора УВМ."""

import csv
import sys
import unittest
from argparse import Namespace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cli import run
from interpreter import Interpreter
from memory import Memory

DUMP_PATH = ROOT / "tests" / "test_dump.csv"

# Бинарное представление tests/test_program.yaml:
# 20 команд по 5 байт, собрано по спецификации варианта 15.
PROGRAM_BYTES = (
    b"\x5d\x20\x03\x00\x00"  # load_const  B=0, C=100
    b"\x38\x00\x00\x00\x00"  # write_mem   B=0, C=0
    b"\x5d\x40\x06\x00\x00"  # load_const  B=0, C=200
    b"\x38\x08\x00\x00\x00"  # write_mem   B=0, C=1
    b"\x5d\x60\x09\x00\x00"  # load_const  B=0, C=300
    b"\x38\x10\x00\x00\x00"  # write_mem   B=0, C=2
    b"\x5d\x80\x0c\x00\x00"  # load_const  B=0, C=400
    b"\x38\x18\x00\x00\x00"  # write_mem   B=0, C=3
    b"\x5d\xa0\x0f\x00\x00"  # load_const  B=0, C=500
    b"\x38\x20\x00\x00\x00"  # write_mem   B=0, C=4
    b"\x9f\x00\x00\x00\x00"  # read_mem    B=1, C=0
    b"\xb8\x50\x00\x00\x00"  # write_mem   B=1, C=10
    b"\x9f\x08\x00\x00\x00"  # read_mem    B=1, C=1
    b"\xb8\x58\x00\x00\x00"  # write_mem   B=1, C=11
    b"\x9f\x10\x00\x00\x00"  # read_mem    B=1, C=2
    b"\xb8\x60\x00\x00\x00"  # write_mem   B=1, C=12
    b"\x9f\x18\x00\x00\x00"  # read_mem    B=1, C=3
    b"\xb8\x68\x00\x00\x00"  # write_mem   B=1, C=13
    b"\x9f\x20\x00\x00\x00"  # read_mem    B=1, C=4
    b"\xb8\x70\x00\x00\x00"  # write_mem   B=1, C=14
)

EXPECTED = [100, 200, 300, 400, 500]


def _write_test_program(path: Path) -> None:
    """Записывает бинарную программу во временный файл."""
    path.write_bytes(PROGRAM_BYTES)


class MemoryTestCase(unittest.TestCase):
    """Проверка модели памяти УВМ."""

    def test_read_write_data(self):
        """Запись и чтение из памяти данных."""
        memory = Memory()
        memory.write_data(5, 42)
        self.assertEqual(memory.read_data(5), 42)

    def test_read_write_register(self):
        """Запись и чтение регистра."""
        memory = Memory()
        memory.write_register(3, 77)
        self.assertEqual(memory.read_register(3), 77)

    def test_invalid_data_address(self):
        """Неверный адрес памяти вызывает IndexError."""
        memory = Memory()
        with self.assertRaises(IndexError):
            memory.read_data(9999)

    def test_invalid_register_index(self):
        """Неверный индекс регистра вызывает IndexError."""
        memory = Memory()
        with self.assertRaises(IndexError):
            memory.write_register(999, 0)


class InterpreterTestCase(unittest.TestCase):
    """Проверка интерпретатора программ УВМ."""

    def setUp(self):
        """Подготавливает временный файл программы."""
        self.program_path = (
            ROOT / "tests" / "test_program.bin"
        )
        _write_test_program(self.program_path)

    def tearDown(self):
        """Удаляет временные файлы."""
        for path in (self.program_path, DUMP_PATH):
            if path.exists():
                path.unlink()

    def test_copy_array(self):
        """Программа корректно копирует массив."""
        interp = Interpreter()
        interp.load(PROGRAM_BYTES)
        interp.run()
        src = [
            interp.memory.read_data(i) for i in range(5)
        ]
        dst = [
            interp.memory.read_data(i) for i in range(10, 15)
        ]
        self.assertEqual(src, EXPECTED)
        self.assertEqual(dst, EXPECTED)
        self.assertEqual(interp.steps, 20)

    def test_dump_range(self):
        """Дамп возвращает корректные пары адрес-значение."""
        interp = Interpreter()
        interp.load(PROGRAM_BYTES)
        interp.run()
        dump = interp.memory.dump_range(10, 15)
        self.assertEqual(
            dump,
            [(10, 100), (11, 200), (12, 300),
             (13, 400), (14, 500)],
        )


class CliTestCase(unittest.TestCase):
    """Проверка CLI интерпретатора."""

    def setUp(self):
        """Готовит временные файлы для CLI."""
        self.program_path = (
            ROOT / "tests" / "test_program.bin"
        )
        _write_test_program(self.program_path)

    def tearDown(self):
        """Удаляет временные файлы."""
        for path in (self.program_path, DUMP_PATH):
            if path.exists():
                path.unlink()

    def test_cli_produces_csv(self):
        """CLI создаёт корректный CSV-дамп."""
        args = Namespace(
            program=str(self.program_path),
            dump=str(DUMP_PATH),
            range="0-15",
        )
        self.assertEqual(run(args), 0)
        with open(DUMP_PATH, encoding="utf-8") as stream:
            rows = list(csv.reader(stream))
        self.assertEqual(rows[0], ["address", "value"])
        values = {
            int(r[0]): int(r[1]) for r in rows[1:]
        }
        for i, value in enumerate(EXPECTED):
            self.assertEqual(values[i], value)
            self.assertEqual(values[i + 10], value)

    def test_cli_invalid_range(self):
        """CLI возвращает 1 при неверном диапазоне."""
        args = Namespace(
            program=str(self.program_path),
            dump=str(DUMP_PATH),
            range="5-2",
        )
        self.assertEqual(run(args), 1)


if __name__ == "__main__":
    unittest.main()
