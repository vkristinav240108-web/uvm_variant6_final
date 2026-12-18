"""Декодер машинного кода УВМ (Вариант №6).

Преобразует байтовый поток машинного кода обратно в
промежуточное представление (IR).
"""

from uvm.isa import (
    OP_LOAD_CONST,
    OP_READ_MEM,
    OP_WRITE_MEM,
    OP_SHIFT_LEFT,
    OP_TO_MNEMONIC,
    bits,
)

LOAD_CONST_BYTES = 4
READ_MEM_BYTES = 5
WRITE_MEM_BYTES = 5
SHIFT_LEFT_BYTES = 6


class DecodeError(Exception):
    """Исключение при ошибке декодирования машинного кода."""


def decode_load_const(data: bytes, pos: int) -> tuple[dict, int]:
    """Декодировать команду LOAD_CONST из потока байтов."""
    size = LOAD_CONST_BYTES
    if pos + size > len(data):
        raise DecodeError(
            f"Недостаточно байт для LOAD_CONST на позиции {pos}"
        )
    chunk = data[pos:pos + size]
    value = int.from_bytes(chunk, "little")
    cmd = {
        "mnemonic": OP_TO_MNEMONIC[OP_LOAD_CONST],
        "opcode": OP_LOAD_CONST,
        "register": bits(value, 28, 30),
        "const": bits(value, 8, 27),
    }
    return cmd, pos + size


def decode_read_mem(data: bytes, pos: int) -> tuple[dict, int]:
    """Декодировать команду READ_MEM из потока байтов."""
    size = READ_MEM_BYTES
    if pos + size > len(data):
        raise DecodeError(
            f"Недостаточно байт для READ_MEM на позиции {pos}"
        )
    chunk = data[pos:pos + size]
    value = int.from_bytes(chunk, "little")
    cmd = {
        "mnemonic": OP_TO_MNEMONIC[OP_READ_MEM],
        "opcode": OP_READ_MEM,
        "register": bits(value, 35, 37),
        "address": bits(value, 8, 34),
    }
    return cmd, pos + size


def decode_write_mem(data: bytes, pos: int) -> tuple[dict, int]:
    """Декодировать команду WRITE_MEM из потока байтов."""
    size = WRITE_MEM_BYTES
    if pos + size > len(data):
        raise DecodeError(
            f"Недостаточно байт для WRITE_MEM на позиции {pos}"
        )
    chunk = data[pos:pos + size]
    value = int.from_bytes(chunk, "little")
    cmd = {
        "mnemonic": OP_TO_MNEMONIC[OP_WRITE_MEM],
        "opcode": OP_WRITE_MEM,
        "register": bits(value, 35, 37),
        "address": bits(value, 8, 34),
    }
    return cmd, pos + size


def decode_shift_left(data: bytes, pos: int) -> tuple[dict, int]:
    """Декодировать команду SHIFT_LEFT из потока байтов."""
    size = SHIFT_LEFT_BYTES
    if pos + size > len(data):
        raise DecodeError(
            f"Недостаточно байт для SHIFT_LEFT на позиции {pos}"
        )
    chunk = data[pos:pos + size]
    value = int.from_bytes(chunk, "little")
    cmd = {
        "mnemonic": OP_TO_MNEMONIC[OP_SHIFT_LEFT],
        "opcode": OP_SHIFT_LEFT,
        "result_register": bits(value, 8, 10),
        "offset": bits(value, 11, 15),
        "address": bits(value, 16, 42),
        "index_register": bits(value, 43, 45),
    }
    return cmd, pos + size


DECODERS = {
    OP_LOAD_CONST: decode_load_const,
    OP_READ_MEM: decode_read_mem,
    OP_WRITE_MEM: decode_write_mem,
    OP_SHIFT_LEFT: decode_shift_left,
}


def decode_program(data: bytes) -> list[dict]:
    """Декодировать весь поток байтов в список IR-команд."""
    program = []
    pos = 0
    while pos < len(data):
        opcode = data[pos]
        if opcode not in DECODERS:
            raise DecodeError(
                f"Неизвестный код операции: {opcode} на позиции {pos}"
            )
        cmd, pos = DECODERS[opcode](data, pos)
        program.append(cmd)
    return program