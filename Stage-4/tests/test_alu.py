"""Тесты арифметико-логического устройства УВМ."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from alu import abs_value, apply_unary, to_signed
from vm_spec import C_WIDTH_CONST, OP_ABS

NEGATIVE = -7
POSITIVE = 7
ZERO = 0
SMALL_CODE = 5
ENCODED_NEGATIVE = 262137
UNKNOWN_OPCODE = 0


class AluTestCase(unittest.TestCase):
    """Проверка унарной операции и знакового преобразования."""

    def test_abs_negative(self):
        """Модуль отрицательного числа положителен."""
        self.assertEqual(abs_value(NEGATIVE), POSITIVE)

    def test_abs_positive(self):
        """Модуль положительного числа не меняется."""
        self.assertEqual(abs_value(POSITIVE), POSITIVE)

    def test_abs_zero(self):
        """Модуль нуля равен нулю."""
        self.assertEqual(abs_value(ZERO), ZERO)

    def test_apply_unary(self):
        """Диспетчер АЛУ вызывает abs по опкоду команды."""
        self.assertEqual(apply_unary(OP_ABS, NEGATIVE), POSITIVE)

    def test_unknown_opcode(self):
        """Неизвестный опкод приводит к отказу."""
        with self.assertRaises(ValueError):
            apply_unary(UNKNOWN_OPCODE, POSITIVE)

    def test_to_signed_negative(self):
        """Дополнительный код даёт отрицательное число."""
        value = to_signed(ENCODED_NEGATIVE, C_WIDTH_CONST)
        self.assertEqual(value, NEGATIVE)

    def test_to_signed_positive(self):
        """Малые коды остаются положительными."""
        value = to_signed(SMALL_CODE, C_WIDTH_CONST)
        self.assertEqual(value, SMALL_CODE)


if __name__ == "__main__":
    unittest.main()
