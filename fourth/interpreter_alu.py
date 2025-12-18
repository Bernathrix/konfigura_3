#!/usr/bin/env python3
"""
Интерпретатор для УВМ (вариант 12) с АЛУ
Этап 4: Реализация арифметико-логического устройства
"""

import argparse
import sys
import xml.etree.ElementTree as ET
import csv
from typing import List, Tuple, Optional


class ALU:
    """Арифметико-логическое устройство УВМ"""

    @staticmethod
    def execute_gt(acc_value: int, mem_value: int) -> int:
        """
        Операция сравнения: больше чем (>)

        Args:
            acc_value: значение аккумулятора
            mem_value: значение из памяти

        Returns:
            1 если acc_value > mem_value, иначе 0
        """
        return 1 if acc_value > mem_value else 0


class UVMInterpreterALU:
    """Интерпретатор Учебной Виртуальной Машины с АЛУ"""

    def __init__(self, mem_size: int = 4096):
        """
        Инициализация интерпретатора с АЛУ

        Args:
            mem_size: размер памяти в словах (32-битных)
        """
        self.mem_size = mem_size
        self.memory = [0] * mem_size  # Объединенная память команд и данных
        self.accumulator = 0  # Регистр-аккумулятор
        self.pc = 0  # Счетчик команд
        self.halted = False
        self.alu = ALU()  # АЛУ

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
        """
        # Извлекаем 5 байт из 32-битного слова
        byte0 = (word >> 0) & 0xFF
        byte1 = (word >> 8) & 0xFF
        byte2 = (word >> 16) & 0xFF
        byte3 = (word >> 24) & 0xFF

        # Байт 4 не используется (в 32-битном слове только 4 байта)

        # Поле A: биты 0-6 первого байта
        opcode = byte0 & 0x7F

        # Определяем тип команды по opcode
        if opcode == 89:  # load_const
            # B = 29 бит: byte1 + byte2 + byte3 + 5 бит из byte0
            # byte0: [A7 A6 A5 A4 A3 A2 A1 | B28 B27 B26 B25 B24]
            # byte1: B23-B16
            # byte2: B15-B8
            # byte3: B7-B0

            # Извлекаем старшие 5 бит B из byte0
            b_high = (byte0 >> 7) & 0x1F  # 5 бит

            # Формируем 29-битное значение B
            operand = (b_high << 24) | (byte3 << 16) | (byte2 << 8) | byte1

        else:  # read_mem, write_mem, gt
            # B = 11 бит: byte1 + 3 бита из byte2
            # byte0: [A7 A6 A5 A4 A3 A2 A1 | 0 0 0 0 0]
            # byte1: B7-B0
            # byte2: [0 0 0 0 0 | B10 B9 B8]

            # Извлекаем 3 бита из byte2
            b_high = (byte2 >> 5) & 0x07  # 3 бита

            # Формируем 11-битное значение B
            operand = (b_high << 8) | byte1

        return opcode, operand

    # Реализация команд с использованием АЛУ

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
        """
        Операция сравнения через АЛУ: аккумулятор > память[addr]
        """
        if 0 <= operand < self.mem_size:
            mem_value = self.memory[operand]
            # Используем АЛУ для выполнения операции
            self.accumulator = self.alu.execute_gt(self.accumulator, mem_value)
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
        """
        print("Запуск интерпретатора с АЛУ...")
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
        print(f"Дамп памяти сохранен в {output_file} (XML)")

    def test_gt_operation(self):
        """
        Тестовая программа для проверки операции gt через АЛУ
        """
        print("\n=== Тест операции gt через АЛУ ===")

        # Тест 1: ACC > MEM (должно вернуть 1)
        print("\nТест 1: 100 > 50")
        self.accumulator = 100
        self.memory[500] = 50
        print(f"  ACC до: {self.accumulator}")
        print(f"  MEM[500] до: {self.memory[500]}")

        # Сохраняем состояние
        saved_pc = self.pc
        saved_halted = self.halted

        # Эмулируем выполнение команды gt
        self.op_gt(500)

        print(f"  ACC после: {self.accumulator} (ожидается: 1)")

        # Проверка
        if self.accumulator == 1:
            print("  ✓ Тест 1 пройден")
        else:
            print(f"  ✗ Тест 1 не пройден: получили {self.accumulator}")

        # Восстанавливаем состояние
        self.pc = saved_pc
        self.halted = saved_halted

        # Тест 2: ACC < MEM (должно вернуть 0)
        print("\nТест 2: 30 > 70")
        self.accumulator = 30
        self.memory[501] = 70
        print(f"  ACC до: {self.accumulator}")
        print(f"  MEM[501] до: {self.memory[501]}")

        self.op_gt(501)

        print(f"  ACC после: {self.accumulator} (ожидается: 0)")

        if self.accumulator == 0:
            print("  ✓ Тест 2 пройден")
        else:
            print(f"  ✗ Тест 2 не пройден: получили {self.accumulator}")

        # Тест 3: ACC == MEM (должно вернуть 0)
        print("\nТест 3: 42 > 42")
        self.accumulator = 42
        self.memory[502] = 42
        print(f"  ACC до: {self.accumulator}")
        print(f"  MEM[502] до: {self.memory[502]}")

        self.op_gt(502)

        print(f"  ACC после: {self.accumulator} (ожидается: 0)")

        if self.accumulator == 0:
            print("  ✓ Тест 3 пройден")
        else:
            print(f"  ✗ Тест 3 не пройден: получили {self.accumulator}")

        # Тест 4: Отрицательные числа
        print("\nТест 4: -10 > -20")
        self.accumulator = -10
        self.memory[503] = -20
        print(f"  ACC до: {self.accumulator}")
        print(f"  MEM[503] до: {self.memory[503]}")

        self.op_gt(503)

        print(f"  ACC после: {self.accumulator} (ожидается: 1)")

        if self.accumulator == 1:
            print("  ✓ Тест 4 пройден")
        else:
            print(f"  ✗ Тест 4 не пройден: получили {self.accumulator}")

        # Восстанавливаем состояние
        self.pc = saved_pc
        self.halted = saved_halted

        print("\n=== Завершение теста операции gt ===")
        return True

    def run_gt_test_program(self):
        """
        Запуск тестовой программы для gt
        """
        print("\n=== Запуск тестовой программы для gt ===")

        # Создаем тестовые данные
        test_data = [
            (100, 50, 1),  # 100 > 50 = 1
            (30, 70, 0),  # 30 > 70 = 0
            (42, 42, 0),  # 42 > 42 = 0
            (-10, -20, 1),  # -10 > -20 = 1
            (0, -5, 1),  # 0 > -5 = 1
        ]

        results = []

        for idx, (acc_val, mem_val, expected) in enumerate(test_data):
            # Устанавливаем значения
            self.accumulator = acc_val
            self.memory[600 + idx] = mem_val

            # Сохраняем состояние
            saved_pc = self.pc
            saved_halted = self.halted

            # Выполняем операцию
            self.op_gt(600 + idx)
            result = self.accumulator

            # Восстанавливаем состояние
            self.pc = saved_pc
            self.halted = saved_halted

            # Проверяем результат
            success = result == expected
            results.append((idx, acc_val, mem_val, expected, result, success))

            print(f"Тест {idx + 1}: {acc_val} > {mem_val} = {result} "
                  f"(ожидалось: {expected}) {'✓' if success else '✗'}")

        # Выводим статистику
        passed = sum(1 for _, _, _, _, _, success in results if success)
        total = len(results)

        print(f"\nРезультаты: {passed}/{total} тестов пройдено")

        if passed == total:
            print("✓ Все тесты операции gt пройдены успешно")
        else:
            print("✗ Некоторые тесты не пройдены")

        return results


def main():
    parser = argparse.ArgumentParser(
        description='Интерпретатор УВМ с АЛУ (вариант 12) - Этап 4'
    )
    parser.add_argument(
        'input',
        help='Путь к бинарному файлу с программой',
        nargs='?'  # Делаем аргумент необязательным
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
        '-t', '--test-gt',
        action='store_true',
        help='Запустить тест операции gt через АЛУ'
    )
    parser.add_argument(
        '-p', '--test-program',
        action='store_true',
        help='Запустить тестовую программу для операции gt'
    )
    parser.add_argument(
        '-m', '--max-steps',
        type=int,
        default=1000,
        help='Максимальное количество шагов выполнения'
    )

    args = parser.parse_args()

    # Создаем интерпретатор с АЛУ
    interpreter = UVMInterpreterALU(mem_size=4096)

    # Если указан входной файл - загружаем программу
    if args.input:
        interpreter.load_program(args.input)

        # Выполняем программу
        interpreter.run(max_steps=args.max_steps)

        # Сохраняем дамп памяти
        interpreter.dump_memory_xml(args.output, args.start, args.end)

    # Если запрошен тест операции gt
    if args.test_gt:
        interpreter.test_gt_operation()

    # Если запрошена тестовая программа
    if args.test_program:
        interpreter.run_gt_test_program()

    # Если ничего не указано - выводим справку
    if not args.input and not args.test_gt and not args.test_program:
        print("Использование:")
        print("  python interpreter_alu.py <program.bin>  # Запуск программы")
        print("  python interpreter_alu.py -t            # Тест операции gt")
        print("  python interpreter_alu.py -p            # Тестовая программа gt")


if __name__ == '__main__':
    main()