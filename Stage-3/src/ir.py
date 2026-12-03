"""Промежуточное представление команд УВМ."""

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class Instruction:
    """Команда УВМ: опкод A и значения полей B и C."""

    opcode: int
    fields: Dict[str, int] = field(default_factory=dict)

    def describe(self) -> str:
        """Возвращает поля команды в формате спецификации УВМ."""
        parts = [f"A={self.opcode}"]
        parts.extend(
            f"{name}={number}"
            for name, number in self.fields.items()
        )
        return ", ".join(parts)
