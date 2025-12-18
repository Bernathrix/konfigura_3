#!/usr/bin/env python3
"""
Интерпретатор для УВМ (вариант 12)
Этап 3: Интерпретатор и операции с памятью
"""

import argparse
import sys
import xml.etree.ElementTree as ET
from typing import List, Tuple


class UVMInterpreter:
    """Интерпретатор Учебной Виртуальной Машины (вариант 12)"""

    def __init__(self, mem_size: int = 4096):
        """
        Инициализация интерпретатора

        Args:
            mem_size: размер памяти в словах (32-битных)
        """
        self.mem_size = mem_size
        self.memory = [0] * mem_size  # Объединенная память команд и данных
        self.accumulator = 0  # Регистр-аккумулятор
        self.pc = 0  # Счетчик команд
        self.halted = False

        # Коды операций (для декодирования)
        self.OPCODES = {
            89: self.op_load_const,
            42: self.op_read_mem,
            33: self.op_write_mem,
            72: self.op_gt,
        }

    def load_program(self, binary_file: str):
        """
        Загрузка бинарной программы в память

        Args:
            binary_file: путь к бинарному файлу с программой
        """
        try:
            with open(binary_file, 'rb') as f:
                data = f.read()

            # Каждая команда - 5 байт
            if len(data) % 5 != 0:
                print(f"Предупреждение: размер файла ({len(data)} байт) не кратен 5")

            # Загружаем команды в начало памяти
            for i in range(0, len(data), 5):
                if i + 5 > len(data):
                    break

                # Упаковываем 5 байт в 32-битное слово
                word = 0
                for j in range(5):
                    word |= data[i + j] << (j * 8)

                self.memory[i // 5] = word

            print(f"Загружено {len(data) // 5} команд ({len(data)} байт)")

        except FileNotFoundError:
            print(f"Ошибка: файл '{binary_file}' не найден")
            sys.exit(1)
        except Exception as e:
            print(f"Ошибка загрузки программы: {e}")
            sys.exit(1)

    def decode_command(self, word: int) -> Tuple[int, int]:
        """
        Декодирование команды из 32-битного слова

        Returns:
            (opcode, operand)
        """
        # Извлекаем байты
        byte0 = (word >> 0) & 0xFF
        byte1 = (word >> 8) & 0xFF
        byte2 = (word >> 16) & 0xFF

        # A = биты 0-6 первого байта
        opcode = byte0 & 0x7F

        # Определяем тип команды по opcode
        if opcode == 89:  # load_const
            # B = 29 бит: byte1-4
            operand = ((byte2 & 0x1F) << 24) | (byte2 << 16) | (byte1 << 8) | byte0
            operand >>= 7  # Убираем поле A
        else:  # read_mem, write_mem, gt
            # B = 11 бит: byte1 + младшие 3 бита byte2
            operand = ((byte2 & 0x07) << 8) | byte1

        return opcode, operand

    # Реализация команд

    def op_load_const(self, operand: int):
        """Загрузка константы в аккумулятор"""
        self.accumulator = operand

    def op_read_mem(self, operand: int):
        """Чтение из памяти в аккумулятор"""
        if 0 <= operand < self.mem_size:
            self.accumulator = self.memory[operand]
        else:
            print(f"Ошибка: попытка чтения по недопустимому адресу {operand}")
            self.halted = True

    def op_write_mem(self, operand: int):
        """Запись аккумулятора в память"""
        if 0 <= operand < self.mem_size:
            self.memory[operand] = self.accumulator
        else:
            print(f"Ошибка: попытка записи по недопустимому адресу {operand}")
            self.halted = True

    def op_gt(self, operand: int):
        """Сравнение: аккумулятор > память[addr]"""
        if 0 <= operand < self.mem_size:
            mem_value = self.memory[operand]
            self.accumulator = 1 if self.accumulator > mem_value else 0
        else:
            print(f"Ошибка: попытка чтения по недопустимому адресу {operand}")
            self.halted = True

    def execute_step(self) -> bool:
        """
        Выполнение одной команды

        Returns:
            True если выполнение продолжается, False если завершено
        """
        if self.halted or self.pc >= self.mem_size:
            return False

        # Чтение команды из памяти
        word = self.memory[self.pc]
        if word == 0:
            self.pc += 1
            return True

        # Декодирование
        opcode, operand = self.decode_command(word)

        # Выполнение
        if opcode in self.OPCODES:
            self.OPCODES[opcode](operand)
        else:
            print(f"Ошибка: неизвестный код операции {opcode}")
            self.halted = True
            return False

        # Переход к следующей команде
        self.pc += 1
        return True

    def run(self, max_steps: int = 1000):
        """
        Выполнение программы

        Args:
            max_steps: максимальное количество шагов выполнения
        """
        print("Запуск интерпретатора...")
        steps = 0

        while steps < max_steps and self.execute_step():
            steps += 1

        if steps >= max_steps:
            print(f"Достигнут лимит шагов ({max_steps})")
        elif self.halted:
            print("Выполнение завершено (останов)")
        else:
            print("Выполнение завершено")

        print(f"Выполнено шагов: {steps}")
        print(f"Значение аккумулятора: {self.accumulator}")

    def dump_memory_xml(self, output_file: str, start_addr: int = 0, end_addr: int = None):
        """
        Дамп памяти в формате XML

        Args:
            output_file: путь к выходному XML-файлу
            start_addr: начальный адрес для дампа
            end_addr: конечный адрес для дампа (если None - до конца памяти)
        """
        if end_addr is None:
            end_addr = self.mem_size - 1

        if start_addr < 0 or end_addr >= self.mem_size or start_addr > end_addr:
            print(f"Ошибка: недопустимый диапазон адресов {start_addr}-{end_addr}")
            return

        # Создаем XML-структуру
        root = ET.Element("memory_dump")
        root.set("start_addr", str(start_addr))
        root.set("end_addr", str(end_addr))

        # Добавляем данные памяти
        for addr in range(start_addr, end_addr + 1):
            cell = ET.SubElement(root, "cell")
            cell.set("address", str(addr))
            cell.set("value", str(self.memory[addr]))
            cell.set("hex", f"0x{self.memory[addr]:08X}")

        # Записываем в файл
        tree = ET.ElementTree(root)
        tree.write(output_file, encoding='utf-8', xml_declaration=True)
        print(f"Дамп памяти сохранен в {output_file}")

    def test_array_copy(self, src_addr: int = 100, dst_addr: int = 200, size: int = 10):
        """
        Тестовая программа: копирование массива

        Args:
            src_addr: начальный адрес исходного массива
            dst_addr: начальный адрес целевого массива
            size: размер массива
        """
        print(f"\nТест: копирование массива из {src_addr} в {dst_addr} (размер {size})")

        # Инициализируем исходный массив
        for i in range(size):
            self.memory[src_addr + i] = i * 10

        print(f"Исходный массив: {self.memory[src_addr:src_addr + size]}")
        print(f"Целевой массив до копирования: {self.memory[dst_addr:dst_addr + size]}")

        # Сохраняем PC
        saved_pc = self.pc

        # Эмулируем программу копирования
        for i in range(size):
            # read_mem src_addr + i
            self.accumulator = self.memory[src_addr + i]
            # write_mem dst_addr + i
            self.memory[dst_addr + i] = self.accumulator

        # Восстанавливаем PC
        self.pc = saved_pc

        print(f"Целевой массив после копирования: {self.memory[dst_addr:dst_addr + size]}")

        # Проверка
        success = True
        for i in range(size):
            if self.memory[src_addr + i] != self.memory[dst_addr + i]:
                success = False
                break

        if success:
            print("✓ Тест копирования массива пройден")
        else:
            print("✗ Тест копирования массива не пройден")


def main():
    parser = argparse.ArgumentParser(
        description='Интерпретатор УВМ (вариант 12) - Этап 3'
    )
    parser.add_argument(
        'input',
        help='Путь к бинарному файлу с программой'
    )
    parser.add_argument(
        '-o', '--output',
        help='Путь к файлу для дампа памяти (XML)',
        default='memory_dump.xml'
    )
    parser.add_argument(
        '-s', '--start',
        type=int,
        default=0,
        help='Начальный адрес для дампа памяти'
    )
    parser.add_argument(
        '-e', '--end',
        type=int,
        default=100,
        help='Конечный адрес для дампа памяти'
    )
    parser.add_argument(
        '-t', '--test',
        action='store_true',
        help='Запустить тестовую программу копирования массива'
    )
    parser.add_argument(
        '-m', '--max-steps',
        type=int,
        default=1000,
        help='Максимальное количество шагов выполнения'
    )

    args = parser.parse_args()

    # Создаем интерпретатор
    interpreter = UVMInterpreter(mem_size=4096)

    # Загружаем программу
    interpreter.load_program(args.input)

    # Если нужен тест
    if args.test:
        interpreter.test_array_copy(src_addr=100, dst_addr=200, size=10)

    # Выполняем программу
    interpreter.run(max_steps=args.max_steps)

    # Сохраняем дамп памяти
    interpreter.dump_memory_xml(args.output, args.start, args.end)


if __name__ == '__main__':
    main()