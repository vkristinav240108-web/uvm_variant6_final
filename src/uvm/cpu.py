"""Интерпретатор УВМ (Вариант №6).

Реализует регистры, память данных, базовые команды
и АЛУ (побитовый логический сдвиг влево).
"""

from uvm.isa import (
    OP_LOAD_CONST,
    OP_READ_MEM,
    OP_WRITE_MEM,
    OP_SHIFT_LEFT,
)
from uvm.memory import Memory

REGISTER_COUNT = 8
DEFAULT_MEMORY_SIZE = 1024
MASK_32 = 0xFFFFFFFF


class UVMError(Exception):
    """Исключение при ошибке выполнения программы УВМ."""


class CPU:
    """Процессор учебной виртуальной машины."""

    def __init__(self, memory_size: int = DEFAULT_MEMORY_SIZE):
        """Инициализировать регистры и память данных."""
        self.registers = [0] * REGISTER_COUNT
        self.memory = Memory(memory_size)
        self.pc = 0
        self.mask = MASK_32

    def get_reg(self, index: int) -> int:
        """Получить значение регистра по номеру."""
        if not 0 <= index < REGISTER_COUNT:
            raise UVMError(f"Регистр вне диапазона: r{index}")
        return self.registers[index]

    def set_reg(self, index: int, value: int) -> None:
        """Записать значение в регистр с учётом 32-битной маски."""
        if not 0 <= index < REGISTER_COUNT:
            raise UVMError(f"Регистр вне диапазона: r{index}")
        self.registers[index] = value & self.mask

    def execute(self, program: list[dict]) -> None:
        """Выполнить всю программу (список IR-команд)."""
        self.pc = 0
        while self.pc < len(program):
            command = program[self.pc]
            self.pc += 1
            self.execute_one(command)

    def execute_one(self, cmd: dict) -> None:
        """Выполнить одну IR-команду."""
        opcode = cmd["opcode"]

        if opcode == OP_LOAD_CONST:
            self.set_reg(cmd["register"], cmd["const"])

        elif opcode == OP_READ_MEM:
            value = self.memory.read(cmd["address"])
            self.set_reg(cmd["register"], value)

        elif opcode == OP_WRITE_MEM:
            value = self.get_reg(cmd["register"])
            self.memory.write(cmd["address"], value)

        elif opcode == OP_SHIFT_LEFT:
            self._execute_shift_left(cmd)

        else:
            raise UVMError(f"Неизвестная команда: opcode={opcode}")

    def _execute_shift_left(self, cmd: dict) -> None:
        """Выполнить команду SHIFT_LEFT (сдвиг влево)."""
        addr1 = (
            self.get_reg(cmd["index_register"]) + cmd["offset"]
        )
        val1 = self.memory.read(addr1)
        val2 = self.memory.read(cmd["address"])
        result = (val1 << val2) & self.mask
        self.set_reg(cmd["result_register"], result)