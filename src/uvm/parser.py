"""Парсер текста ассемблера УВМ (Вариант №6).

Преобразует исходный текст на ассемблере в промежуточное
представление (IR) — список словарей с полями команд.
"""

import re

from uvm.isa import MNEMONIC_TO_OP

REG_PATTERN = re.compile(r"r([0-7])", re.IGNORECASE)
MEM_DIRECT_PATTERN = re.compile(r"\[\s*(\d+)\s*\]")
MEM_INDEXED_PATTERN = re.compile(
    r"\[\s*r([0-7])\s*\+\s*(\d+)\s*\]", re.IGNORECASE
)

LOAD_CONST_OPERANDS = 2
READ_MEM_OPERANDS = 2
WRITE_MEM_OPERANDS = 2
SHIFT_LEFT_OPERANDS = 3


class AsmSyntaxError(Exception):
    """Исключение при синтаксической ошибке в тексте ассемблера."""


def parse_register(token: str) -> int:
    """Разобрать токен регистра вида ``rN`` в номер регистра."""
    match = REG_PATTERN.fullmatch(token.strip())
    if not match:
        raise AsmSyntaxError(
            f"Ожидался регистр r0..r7, получено: {token!r}"
        )
    return int(match.group(1))


def parse_mem_direct(token: str) -> int:
    """Разобрать прямой адрес памяти вида ``[число]``."""
    match = MEM_DIRECT_PATTERN.fullmatch(token.strip())
    if not match:
        raise AsmSyntaxError(
            f"Ожидался адрес памяти [число], получено: {token!r}"
        )
    return int(match.group(1))


def parse_mem_indexed(token: str) -> tuple[int, int]:
    """Разобрать индексный адрес ``[rN + смещение]``.

    Возвращает кортеж ``(номер регистра, смещение)``.
    """
    match = MEM_INDEXED_PATTERN.fullmatch(token.strip())
    if not match:
        raise AsmSyntaxError(
            "Ожидался индексный адрес [rN + смещение], "
            f"получено: {token!r}"
        )
    return int(match.group(1)), int(match.group(2))


def strip_comment(line: str) -> str:
    """Удалить комментарий (всё после ``;``) и лишние пробелы."""
    return line.split(";", 1)[0].strip()


def split_operands(rest: str) -> list[str]:
    """Разбить строку операндов по запятым вне квадратных скобок."""
    parts = []
    depth = 0
    current = []
    for char in rest:
        if char == "[":
            depth += 1
        elif char == "]":
            depth -= 1
        if char == "," and depth == 0:
            parts.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    if current:
        parts.append("".join(current).strip())
    return parts


def parse_load_const(operands: list[str], opcode: int) -> dict:
    """Собрать IR-команду LOAD_CONST из операндов."""
    if len(operands) != LOAD_CONST_OPERANDS:
        raise AsmSyntaxError(
            "LOAD_CONST требует 2 операнда: rN, константа"
        )
    return {
        "mnemonic": "LOAD_CONST",
        "opcode": opcode,
        "register": parse_register(operands[0]),
        "const": int(operands[1]),
    }


def parse_read_mem(operands: list[str], opcode: int) -> dict:
    """Собрать IR-команду READ_MEM из операндов."""
    if len(operands) != READ_MEM_OPERANDS:
        raise AsmSyntaxError("READ_MEM требует 2 операнда: rN, [адрес]")
    return {
        "mnemonic": "READ_MEM",
        "opcode": opcode,
        "register": parse_register(operands[0]),
        "address": parse_mem_direct(operands[1]),
    }


def parse_write_mem(operands: list[str], opcode: int) -> dict:
    """Собрать IR-команду WRITE_MEM из операндов."""
    if len(operands) != WRITE_MEM_OPERANDS:
        raise AsmSyntaxError(
            "WRITE_MEM требует 2 операнда: [адрес], rN"
        )
    return {
        "mnemonic": "WRITE_MEM",
        "opcode": opcode,
        "address": parse_mem_direct(operands[0]),
        "register": parse_register(operands[1]),
    }


def parse_shift_left(operands: list[str], opcode: int) -> dict:
    """Собрать IR-команду SHIFT_LEFT из операндов."""
    if len(operands) != SHIFT_LEFT_OPERANDS:
        raise AsmSyntaxError(
            "SHIFT_LEFT требует 3 операнда: "
            "rN, [rM + смещение], [адрес]"
        )
    reg_index, offset = parse_mem_indexed(operands[1])
    return {
        "mnemonic": "SHIFT_LEFT",
        "opcode": opcode,
        "result_register": parse_register(operands[0]),
        "index_register": reg_index,
        "offset": offset,
        "address": parse_mem_direct(operands[2]),
    }


PARSERS = {
    "LOAD_CONST": parse_load_const,
    "READ_MEM": parse_read_mem,
    "WRITE_MEM": parse_write_mem,
    "SHIFT_LEFT": parse_shift_left,
}


def parse_line(line: str) -> dict | None:
    """Разобрать одну строку ассемблера в IR-команду или None."""
    cleaned = strip_comment(line)
    if not cleaned:
        return None

    parts = cleaned.split(None, 1)
    mnemonic = parts[0].upper()
    if mnemonic not in MNEMONIC_TO_OP:
        raise AsmSyntaxError(f"Неизвестная команда: {mnemonic!r}")

    operands = split_operands(parts[1]) if len(parts) > 1 else []
    opcode = MNEMONIC_TO_OP[mnemonic]
    return PARSERS[mnemonic](operands, opcode)


def parse_program(text: str) -> list[dict]:
    """Разобрать весь текст программы в список IR-команд."""
    program = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        try:
            command = parse_line(line)
        except Exception as error:
            raise AsmSyntaxError(f"Строка {lineno}: {error}") from error
        if command is not None:
            program.append(command)
    return program


def format_ir(program: list[dict]) -> str:
    """Сформировать человекочитаемый вывод IR для тестирования."""
    lines = []
    for index, command in enumerate(program):
        fields = ", ".join(
            f"{key}={value}" for key, value in command.items()
        )
        lines.append(f"[{index}] {fields}")
    return "\n".join(lines)