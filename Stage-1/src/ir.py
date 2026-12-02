"""Промежуточное представление команд УВМ.

Модуль определяет структуру Instruction для хранения
разобранной команды с её опкодом и значениями полей.
"""

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class Instruction:
    """Одна команда УВМ в промежуточном представлении.

    Attributes:
        opcode: числовой код операции.
        fields: словарь значений полей команды.
    """

    opcode: int
    fields: Dict[str, int] = field(default_factory=dict)

    def format_fields(self) -> str:
        """Форматирует команду в стиле тестов спецификации."""
        parts = [f"A={self.opcode}"]
        for key in ("B", "C"):
            if key in self.fields:
                parts.append(f"{key}={self.fields[key]}")
        return ", ".join(parts)
