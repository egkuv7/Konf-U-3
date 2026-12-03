"""Тесты интерпретатора УВМ с поддержкой abs().

PROGRAM_BYTES — код программы tests/test_program.yaml: копирование
массива [100, 200, 300, 400, 500] из адресов 0—4 в адреса 10—14.
ABS_PROGRAM_BYTES — код программы tests/test_abs.yaml: модуль
вектора [-7, 0, 5, -100] с записью в адреса 10—13 и на месте.
Отрицательные константы заданы в дополнительном коде 18 бит.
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
from vm_spec import OP_ABS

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

ABS_PROGRAM_BYTES = (
    b"\x5d\xf8\xff\x1f\x00"
    b"\x38\x00\x00\x00\x00"
    b"\x5d\x00\x00\x00\x00"
    b"\x38\x08\x00\x00\x00"
    b"\x5d\x28\x00\x00\x00"
    b"\x38\x10\x00\x00\x00"
    b"\x5d\xe0\xfc\x1f\x00"
    b"\x38\x18\x00\x00\x00"
    b"\xdd\x00\x00\x00\x00"
    b"\x5d\x51\x00\x00\x00"
    b"\xc1\x10\x00\x00\x00"
    b"\xdd\x08\x00\x00\x00"
    b"\x5d\x59\x00\x00\x00"
    b"\xc1\x10\x00\x00\x00"
    b"\xdd\x10\x00\x00\x00"
    b"\x5d\x61\x00\x00\x00"
    b"\xc1\x10\x00\x00\x00"
    b"\xdd\x18\x00\x00\x00"
    b"\x5d\x69\x00\x00\x00"
    b"\xc1\x10\x00\x00\x00"
    b"\xdd\x00\x00\x00\x00"
    b"\xc1\x08\x00\x00\x00"
    b"\xdd\x08\x00\x00\x00"
    b"\xc1\x08\x00\x00\x00"
    b"\xdd\x10\x00\x00\x00"
    b"\xc1\x08\x00\x00\x00"
    b"\xdd\x18\x00\x00\x00"
    b"\xc1\x08\x00\x00\x00"
)

ABS_ONLY_BYTES = b"\xc1\x10\x00\x00\x00"
SPEC_ABS_BYTES = b"\x41\x31\x00\x00\x00"
SPEC_ABS_B = 2
SPEC_ABS_C = 6

EXPECTED = [100, 200, 300, 400, 500]
EXPECTED_STEPS = 20
ABS_SOURCE = [-7, 0, 5, -100]
ABS_RESULT = [7, 0, 5, 100]
ABS_STEPS = 28
COPY_START = 0
COPY_DST = 10
COPY_LEN = 5
ABS_DST = 10
ABS_LEN = 4
SRC_REG = 1
DST_REG = 2
NEGATIVE_VALUE = -7
POSITIVE_VALUE = 7
EXIT_OK = 0
EXIT_ERROR = 1
DATA_ADDRESS = 5
DATA_VALUE = 42
REG_INDEX = 3
REG_VALUE = 77
BAD_ADDRESS = 9999
BAD_INDEX = 999
GOOD_RANGE = "0-15"
ABS_RANGE = "10-14"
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
            memory.dump_range(COPY_DST, COPY_START)

    def test_dump_range_beyond_memory(self):
        """Конец диапазона за пределами памяти отклоняется."""
        memory = Memory()
        limit = memory.DEFAULT_MEMORY_SIZE + 1
        with self.assertRaises(IndexError):
            memory.dump_range(COPY_START, limit)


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

    def test_abs_spec_vector(self):
        """Байты abs из спецификации дают поля A=65, B=2, C=6."""
        instr = decode_instruction(SPEC_ABS_BYTES)
        self.assertEqual(instr.opcode, OP_ABS)
        self.assertEqual(instr.fields["B"], SPEC_ABS_B)
        self.assertEqual(instr.fields["C"], SPEC_ABS_C)


class InterpreterTestCase(unittest.TestCase):
    """Проверка интерпретатора программ УВМ."""

    def test_copy_array(self):
        """Программа копирования массива работает как на этапе 3."""
        interp = Interpreter()
        interp.load(PROGRAM_BYTES)
        interp.run()
        dst = [
            interp.memory.read_data(COPY_DST + i)
            for i in range(COPY_LEN)
        ]
        self.assertEqual(dst, EXPECTED)
        self.assertEqual(interp.steps, EXPECTED_STEPS)

    def test_dump_range(self):
        """Дамп возвращает корректные пары адрес-значение."""
        interp = Interpreter()
        interp.load(PROGRAM_BYTES)
        interp.run()
        expected = [
            (COPY_DST + i, value)
            for i, value in enumerate(EXPECTED)
        ]
        dump = interp.memory.dump_range(COPY_DST, COPY_DST + COPY_LEN)
        self.assertEqual(dump, expected)

    def test_abs_copy(self):
        """Модули элементов записаны в новый вектор."""
        interp = Interpreter()
        interp.load(ABS_PROGRAM_BYTES)
        interp.run()
        dst = [
            interp.memory.read_data(ABS_DST + i)
            for i in range(ABS_LEN)
        ]
        self.assertEqual(dst, ABS_RESULT)

    def test_abs_in_place(self):
        """Модули элементов записаны в исходный вектор."""
        interp = Interpreter()
        interp.load(ABS_PROGRAM_BYTES)
        interp.run()
        src = [
            interp.memory.read_data(COPY_START + i)
            for i in range(ABS_LEN)
        ]
        self.assertEqual(src, ABS_RESULT)

    def test_abs_steps(self):
        """Программа abs выполняется за ожидаемое число шагов."""
        interp = Interpreter()
        interp.load(ABS_PROGRAM_BYTES)
        interp.run()
        self.assertEqual(interp.steps, ABS_STEPS)

    def test_abs_single(self):
        """Одна команда abs меняет знак отрицательного числа."""
        interp = Interpreter()
        interp.memory.write_data(COPY_START, NEGATIVE_VALUE)
        interp.memory.write_register(SRC_REG, COPY_START)
        interp.memory.write_register(DST_REG, ABS_DST)
        interp.load(ABS_ONLY_BYTES)
        interp.run()
        value = interp.memory.read_data(ABS_DST)
        self.assertEqual(value, POSITIVE_VALUE)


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
            self.assertEqual(values[COPY_DST + i], value)

    def test_cli_abs_dump(self):
        """CLI сохраняет дамп с результатами abs."""
        self.program_path.write_bytes(ABS_PROGRAM_BYTES)
        with redirect_stdout(io.StringIO()):
            code = run(self._make_args(ABS_RANGE))
        self.assertEqual(code, EXIT_OK)
        with open(self.dump_path, encoding="utf-8") as stream:
            rows = list(csv.reader(stream))
        values = [int(row[1]) for row in rows[1:]]
        self.assertEqual(values, ABS_RESULT)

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
