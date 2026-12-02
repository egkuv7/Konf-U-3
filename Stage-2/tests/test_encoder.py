"""Сверка машинного кода с тестами спецификации УВМ."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from assembler import load_program
from encoder import encode_instruction, encode_program, format_bytes
from vm_spec import CMD_SIZE

PROGRAM_PATH = Path(__file__).resolve().parent / "test_program.yaml"

SPEC_BYTES = (
    "0x5D, 0xD7, 0x02, 0x00, 0x00",
    "0x1F, 0xF5, 0x15, 0x00, 0x00",
    "0xB8, 0x1D, 0x13, 0x00, 0x00",
    "0x41, 0x31, 0x00, 0x00, 0x00",
)


class EncoderTestCase(unittest.TestCase):
    """Проверка транслятора IR в машинное представление."""

    def test_spec_vectors(self):
        """Байты команд совпадают с тестами спецификации."""
        program = load_program(str(PROGRAM_PATH))
        actual = tuple(
            format_bytes(encode_instruction(instr))
            for instr in program
        )
        self.assertEqual(actual, SPEC_BYTES)

    def test_command_size(self):
        """Каждая команда занимает пять байт."""
        program = load_program(str(PROGRAM_PATH))
        for instr in program:
            self.assertEqual(len(encode_instruction(instr)), CMD_SIZE)

    def test_program_size(self):
        """Размер кода равен числу команд по пять байт."""
        program = load_program(str(PROGRAM_PATH))
        code = encode_program(program)
        self.assertEqual(len(code), len(program) * CMD_SIZE)


if __name__ == "__main__":
    unittest.main()
