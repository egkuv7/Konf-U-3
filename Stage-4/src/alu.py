"""Арифметико-логическое устройство УВМ (вариант 15).

Модуль реализует унарную операцию abs() и преобразование
беззнакового кода поля команды в знаковое значение.
"""

from typing import Callable, Dict

from vm_spec import OP_ABS


def abs_value(value: int) -> int:
    """Возвращает модуль целого числа."""
    return abs(value)


def to_signed(value: int, width: int) -> int:
    """Интерпретирует код ширины width как знаковое число."""
    modulus = 1 << width
    sign_bit = modulus >> 1
    if value >= sign_bit:
        return value - modulus
    return value


UNARY_OPS: Dict[int, Callable[[int], int]] = {
    OP_ABS: abs_value,
}


def apply_unary(opcode: int, value: int) -> int:
    """Применяет унарную операцию АЛУ по опкоду команды."""
    if opcode not in UNARY_OPS:
        raise ValueError(f"Неизвестная унарная операция: {opcode}")
    return UNARY_OPS[opcode](value)
