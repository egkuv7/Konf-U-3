"""Разбор подмножества YAML средствами стандартной библиотеки.

Поддерживаемая форма записи программы:

    - load_const:
        B: 14
        C: 90

Отступы задаются только пробелами: элемент списка - без отступа,
поля команды - четыре пробела.
"""

ITEM_PREFIX = "- "
KEY_SEPARATOR = ":"
COMMENT_MARKER = "#"
ITEM_INDENT = 0
FIELD_INDENT = 4
NUMBER_BASE = 0


def _clean_lines(text):
    """Возвращает непустые строки без хвостовых комментариев."""
    result = []
    for raw in text.splitlines():
        line = raw.split(COMMENT_MARKER, 1)[0].rstrip()
        if line.strip():
            result.append(line)
    return result


def _indent_of(line):
    """Возвращает величину отступа строки в пробелах."""
    return len(line) - len(line.lstrip(" "))


def _split_pair(body):
    """Разбирает фрагмент вида 'ключ: значение' на пару строк."""
    if KEY_SEPARATOR not in body:
        raise ValueError(f"Ожидалось 'ключ: значение': {body}")
    name, _, rest = body.partition(KEY_SEPARATOR)
    return name.strip(), rest.strip()


def _to_number(text):
    """Преобразует запись числа в int, поддерживая вид 0x."""
    try:
        return int(text, NUMBER_BASE)
    except ValueError as err:
        raise ValueError(f"Ожидалось целое число: {text}") from err


def _start_command(body):
    """Создаёт мнемонику и пустой набор полей новой команды."""
    if not body.startswith(ITEM_PREFIX):
        raise ValueError(f"Ожидался элемент списка: {body}")
    name, value = _split_pair(body[len(ITEM_PREFIX):])
    if value:
        raise ValueError(f"Поля команды {name} задаются ниже")
    return name, {}


def _add_field(fields, body):
    """Добавляет очередное поле в набор полей команды."""
    if fields is None:
        raise ValueError(f"Поле вне команды: {body}")
    name, value = _split_pair(body)
    fields[name] = _to_number(value)


def parse_program(text):
    """Преобразует текст YAML в список словарей команд."""
    commands = []
    fields = None
    for line in _clean_lines(text):
        indent = _indent_of(line)
        body = line.strip()
        if indent == ITEM_INDENT:
            name, fields = _start_command(body)
            commands.append({name: fields})
        elif indent == FIELD_INDENT:
            _add_field(fields, body)
        else:
            raise ValueError(f"Неверный отступ строки: {line}")
    return commands
