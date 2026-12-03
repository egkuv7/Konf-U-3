"""Упрощённый парсер YAML-подобного формата.

Поддерживает подмножество YAML: списки команд,
словари полей, целые числа и комментарии.
Использует только стандартную библиотеку Python.
"""

from typing import Any, Dict, List, Tuple

NOT_FOUND = -1

def _strip_comment(line: str) -> str:
    """Удаляет комментарий из строки."""
    idx = line.find("#")
    if idx == NOT_FOUND:
        return line.rstrip()
    return line[:idx].rstrip()


def _count_indent(line: str) -> int:
    """Возвращает количество пробелов в начале строки."""
    count = 0
    for ch in line:
        if ch == " ":
            count += 1
        else:
            break
    return count


def _to_int(text: str) -> int:
    """Преобразует текст в целое число."""
    return int(text.strip())


def parse_yaml(source: str) -> List[Dict[str, Any]]:
    """Разбирает YAML-строку в список команд.

    Args:
        source: текст в YAML-формате.

    Returns:
        Список словарей, представляющих команды.
    """
    lines = []
    for raw in source.splitlines():
        stripped = _strip_comment(raw)
        if stripped:
            lines.append(stripped)
    result, _ = _parse_items(lines, 0, 0)
    return result


def _parse_items(
    lines: List[str],
    idx: int,
    base: int,
) -> Tuple[List[Dict[str, Any]], int]:
    """Рекурсивно разбирает список элементов."""
    result: List[Dict[str, Any]] = []
    while idx < len(lines):
        line = lines[idx]
        indent = _count_indent(line)
        if indent != base:
            break
        if not line.lstrip().startswith("- "):
            break
        body = line.lstrip()[2:].strip()
        if ":" not in body:
            idx += 1
            continue
        key, _, val = body.partition(":")
        key = key.strip()
        val = val.strip()
        if val:
            result.append({key: _to_int(val)})
            idx += 1
        else:
            idx += 1
            child, idx = _parse_dict(lines, idx)
            result.append({key: child})
    return result, idx


def _parse_dict(
    lines: List[str],
    idx: int,
) -> Tuple[Dict[str, int], int]:
    """Разбирает словарь полей команды."""
    result: Dict[str, int] = {}
    if idx >= len(lines):
        return result, idx
    child_indent = _count_indent(lines[idx])
    while idx < len(lines):
        line = lines[idx]
        indent = _count_indent(line)
        if indent != child_indent:
            break
        if ":" not in line:
            break
        key, _, val = line.partition(":")
        result[key.strip()] = _to_int(val)
        idx += 1
    return result, idx
