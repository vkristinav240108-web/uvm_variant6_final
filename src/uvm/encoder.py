"""Кодировщик команд УВМ (Вариант №6).

Преобразует промежуточное представление (IR) в байтовые
последовательности машинного кода.
"""

from uvm.isa import (
    OP_LOAD_CONST,
    OP_READ_MEM,
    OP_WRITE_MEM,
    OP_SHIFT_LEFT,
    pack_bits,
)

LOAD_CONST_BYTES = 4
READ_MEM_BYTES = 5
WRITE_MEM_BYTES = 5
SHIFT_LEFT_BYTES = 6


def encode_load_const(cmd: dict) -> bytes:
    """Закодировать команду LOAD_CONST в 4 байта."""
    value = pack_bits([
        (cmd["opcode"], 0, 7),
        (cmd["const"], 8, 27),
        (cmd["register"], 28, 30),
    ])
    return value.to_bytes(LOAD_CONST_BYTES, "little")


def encode_read_mem(cmd: dict) -> bytes:
    """Закодировать команду READ_MEM в 5 байт."""
    value = pack_bits([
        (cmd["opcode"], 0, 7),
        (cmd["address"], 8, 34),
        (cmd["register"], 35, 37),
    ])
    return value.to_bytes(READ_MEM_BYTES, "little")


def encode_write_mem(cmd: dict) -> bytes:
    """Закодировать команду WRITE_MEM в 5 байт."""
    value = pack_bits([
        (cmd["opcode"], 0, 7),
        (cmd["address"], 8, 34),
        (cmd["register"], 35, 37),
    ])
    return value.to_bytes(WRITE_MEM_BYTES, "little")


def encode_shift_left(cmd: dict) -> bytes:
    """Закодировать команду SHIFT_LEFT в 6 байт."""
    value = pack_bits([
        (cmd["opcode"], 0, 7),
        (cmd["result_register"], 8, 10),
        (cmd["offset"], 11, 15),
        (cmd["address"], 16, 42),
        (cmd["index_register"], 43, 45),
    ])
    return value.to_bytes(SHIFT_LEFT_BYTES, "little")


ENCODERS = {
    OP_LOAD_CONST: encode_load_const,
    OP_READ_MEM: encode_read_mem,
    OP_WRITE_MEM: encode_write_mem,
    OP_SHIFT_LEFT: encode_shift_left,
}


def encode_command(cmd: dict) -> bytes:
    """Преобразовать одну IR-команду в байты машинного кода."""
    opcode = cmd["opcode"]
    if opcode not in ENCODERS:
        raise ValueError(f"Неизвестный код команды: {opcode}")
    return ENCODERS[opcode](cmd)


def encode_program(program: list[dict]) -> bytes:
    """Кодировать весь список команд в единый поток байтов."""
    chunks = [encode_command(cmd) for cmd in program]
    return b"".join(chunks)


def format_bytes(data: bytes) -> str:
    """Отформатировать байты в виде ``0xCF, 0x9B, ...``."""
    return ", ".join(f"0x{byte:02X}" for byte in data)