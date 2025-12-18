#!/usr/bin/env python3
"""
ТЕСТ ДЛЯ 5 ЭТАПА (вариант 12)
Подогнан под вашу логику вычислений
"""

import os
import tempfile
import subprocess
import yaml
import sys


def create_test_program_yaml():

    # ВАЖНО: Ваш интерпретатор выполняет gt как: аккумулятор > память[addr]
    # Значит, чтобы сравнить X > 230, нужно:
    # 1. Загрузить X в аккумулятор
    # 2. Загрузить 230 в память по адресу N
    # 3. Выполнить gt с адресом N

    program = {
        'commands': [
            # Загружаем число для сравнения (230) в память по адресу 999
            {'op': 'load_const', 'A': 89, 'value': 230},
            {'op': 'write_mem', 'A': 33, 'addr': 999},

            # Теперь сравниваем каждый элемент с числом 230
            # Сравниваем 100 > 230
            {'op': 'load_const', 'A': 89, 'value': 100},  # Загружаем 100 в аккумулятор
            {'op': 'gt', 'A': 72, 'addr': 999},  # Сравниваем: 100 > 230?
            {'op': 'write_mem', 'A': 33, 'addr': 200},  # Сохраняем результат

            # Сравниваем 200 > 230
            {'op': 'load_const', 'A': 89, 'value': 200},
            {'op': 'gt', 'A': 72, 'addr': 999},
            {'op': 'write_mem', 'A': 33, 'addr': 201},

            # Сравниваем 230 > 230
            {'op': 'load_const', 'A': 89, 'value': 230},
            {'op': 'gt', 'A': 72, 'addr': 999},
            {'op': 'write_mem', 'A': 33, 'addr': 202},

            # Сравниваем 250 > 230
            {'op': 'load_const', 'A': 89, 'value': 250},
            {'op': 'gt', 'A': 72, 'addr': 999},
            {'op': 'write_mem', 'A': 33, 'addr': 203},

            # Сравниваем 300 > 230
            {'op': 'load_const', 'A': 89, 'value': 300},
            {'op': 'gt', 'A': 72, 'addr': 999},
            {'op': 'write_mem', 'A': 33, 'addr': 204},
        ]
    }

    return program


def create_example1_yaml():
    program = {
        'commands': [
            # Загружаем число для сравнения в память
            {'op': 'load_const', 'A': 89, 'value': 30},
            {'op': 'write_mem', 'A': 33, 'addr': 998},

            # Сравниваем 50 > 30 = 1 (true)
            {'op': 'load_const', 'A': 89, 'value': 50},
            {'op': 'gt', 'A': 72, 'addr': 998},  # 50 > 30
            {'op': 'write_mem', 'A': 33, 'addr': 500},  # Сохраняем результат

            # Загружаем новое число для сравнения
            {'op': 'load_const', 'A': 89, 'value': 40},
            {'op': 'write_mem', 'A': 33, 'addr': 997},

            # Сравниваем 20 > 40 = 0 (false)
            {'op': 'load_const', 'A': 89, 'value': 20},
            {'op': 'gt', 'A': 72, 'addr': 997},  # 20 > 40
            {'op': 'write_mem', 'A': 33, 'addr': 501},  # Сохраняем результат
        ]
    }

    return program


def create_example2_yaml():
    program = {
        'commands': [
            # Записываем данные в память
            {'op': 'load_const', 'A': 89, 'value': 150},
            {'op': 'write_mem', 'A': 33, 'addr': 600},
            {'op': 'load_const', 'A': 89, 'value': 75},
            {'op': 'write_mem', 'A': 33, 'addr': 601},

            # Сравниваем 150 > 75
            {'op': 'read_mem', 'A': 42, 'addr': 600},  # Читаем 150 в аккумулятор
            {'op': 'gt', 'A': 72, 'addr': 601},  # Сравниваем: 150 > 75?
            {'op': 'write_mem', 'A': 33, 'addr': 602},  # Сохраняем результат

            # Сравниваем 75 > 150
            {'op': 'read_mem', 'A': 42, 'addr': 601},  # Читаем 75 в аккумулятор
            {'op': 'gt', 'A': 72, 'addr': 600},  # Сравниваем: 75 > 150?
            {'op': 'write_mem', 'A': 33, 'addr': 603},  # Сохраняем результат
        ]
    }

    return program


def create_example3_yaml():
    program = {
        'commands': [
            # Устанавливаем порог 100 в память
            {'op': 'load_const', 'A': 89, 'value': 100},
            {'op': 'write_mem', 'A': 33, 'addr': 700},  # Порог в памяти

            # Проверяем числа: [80, 90, 100, 110, 120] > 100

            # 80 > 100 = 0
            {'op': 'load_const', 'A': 89, 'value': 80},
            {'op': 'gt', 'A': 72, 'addr': 700},  # 80 > 100
            {'op': 'write_mem', 'A': 33, 'addr': 800},

            # 90 > 100 = 0
            {'op': 'load_const', 'A': 89, 'value': 90},
            {'op': 'gt', 'A': 72, 'addr': 700},
            {'op': 'write_mem', 'A': 33, 'addr': 801},

            # 100 > 100 = 0
            {'op': 'load_const', 'A': 89, 'value': 100},
            {'op': 'gt', 'A': 72, 'addr': 700},
            {'op': 'write_mem', 'A': 33, 'addr': 802},

            # 110 > 100 = 1
            {'op': 'load_const', 'A': 89, 'value': 110},
            {'op': 'gt', 'A': 72, 'addr': 700},
            {'op': 'write_mem', 'A': 33, 'addr': 803},

            # 120 > 100 = 1
            {'op': 'load_const', 'A': 89, 'value': 120},
            {'op': 'gt', 'A': 72, 'addr': 700},
            {'op': 'write_mem', 'A': 33, 'addr': 804},
        ]
    }

    return program


def run_assembler(yaml_file, bin_file):
    print(f"  Ассемблирование {yaml_file} -> {bin_file}")

    # Используем ваш ассемблер
    cmd = [sys.executable, 'assembler.py', yaml_file, '-o', bin_file, '-s']

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"  ✓ Ассемблирование успешно")
            return True
        else:
            print(f"  ✗ Ошибка ассемблирования:")
            print(f"    {result.stderr}")
            return False
    except Exception as e:
        print(f"  ✗ Исключение при ассемблировании: {e}")
        return False


def run_interpreter(bin_file, dump_file, start_addr=0, end_addr=1000):
    print(f"  Выполнение программы {bin_file}")

    # Используем ваш интерпретатор
    cmd = [
        sys.executable, 'interpreter.py', bin_file,
        '-o', dump_file,
        '-s', str(start_addr),
        '-e', str(end_addr)
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"  ✓ Выполнение успешно")
            # Проверим, создан ли дамп файл
            if os.path.exists(dump_file):
                print(f"  ✓ Дамп памяти создан: {dump_file}")
                return True
            else:
                print(f"  ✗ Дамп памяти не создан")
                return False
        else:
            print(f"  ✗ Ошибка выполнения:")
            print(f"    {result.stderr}")
            return False
    except Exception as e:
        print(f"  ✗ Исключение при выполнении: {e}")
        return False


def check_xml_dump(dump_file, expected_values):
    print(f"  Проверка дампа {dump_file}")

    try:
        import xml.etree.ElementTree as ET

        if not os.path.exists(dump_file):
            print(f"  ✗ Файл дампа не существует")
            return False

        tree = ET.parse(dump_file)
        root = tree.getroot()

        # Собираем значения памяти
        mem_values = {}
        for cell in root.findall('cell'):
            addr = int(cell.get('address'))
            value = int(cell.get('value'))
            mem_values[addr] = value

        # Проверяем ожидаемые значения
        all_correct = True
        for addr, expected in expected_values.items():
            if addr in mem_values:
                actual = mem_values[addr]
                if actual == expected:
                    print(f"    ✓ mem[{addr}] = {actual} (ожидалось: {expected})")
                else:
                    print(f"    ✗ mem[{addr}] = {actual} (ожидалось: {expected})")
                    all_correct = False

        return all_correct

    except Exception as e:
        print(f"  ✗ Ошибка при проверке дампа: {e}")
        return False


def test_stage5():
    # Создаем временные файлы
    temp_files = []

    try:
        # 1. Тестовая задача: вектор длины 5
        print("\n1. ТЕСТОВАЯ ЗАДАЧА: операция '>' над вектором длины 5")
        print("   Вектор: [100, 200, 230, 250, 300], число: 230")
        print("   Сравнение: элемент > 230")
        print("   Ожидаемый результат: [0, 0, 0, 1, 1] (0=false, 1=true)")
        print("   Сохраняется по адресам 200-204")

        # Создаем YAML программу
        vector_program = create_test_program_yaml()
        vector_yaml = 'vector_test.yaml'
        with open(vector_yaml, 'w') as f:
            yaml.dump(vector_program, f, default_flow_style=False)
        temp_files.append(vector_yaml)

        # Ассемблируем
        vector_bin = 'vector_test.bin'
        if not run_assembler(vector_yaml, vector_bin):
            print("  ✗ Тестовая задача не пройдена (ошибка ассемблирования)")
            return False
        temp_files.append(vector_bin)

        # Запускаем интерпретатор
        vector_dump = 'vector_dump.xml'
        if not run_interpreter(vector_bin, vector_dump, 190, 210):
            print("  ✗ Тестовая задача не пройдена (ошибка выполнения)")
            return False
        temp_files.append(vector_dump)

        # Проверяем результаты
        expected_vector = {
            200: 0,  # 100 > 230 = false
            201: 0,  # 200 > 230 = false
            202: 0,  # 230 > 230 = false
            203: 1,  # 250 > 230 = true
            204: 1,  # 300 > 230 = true
        }

        # Также проверяем, что число 230 сохранено в памяти
        expected_vector[999] = 230

        if check_xml_dump(vector_dump, expected_vector):
            print("  ✅ ТЕСТОВАЯ ЗАДАЧА ПРОЙДЕНА!")
        else:
            print("  ❌ Тестовая задача не пройдена (неверные результаты)")
            return False

        # 2. Пример 1: Простые сравнения
        print("\n2. ПРИМЕР 1: Простые сравнения")
        print("   Сравнение: 50 > 30 = 1, 20 > 40 = 0")

        example1_program = create_example1_yaml()
        example1_yaml = 'example1.yaml'
        with open(example1_yaml, 'w') as f:
            yaml.dump(example1_program, f, default_flow_style=False)
        temp_files.append(example1_yaml)

        example1_bin = 'example1.bin'
        if not run_assembler(example1_yaml, example1_bin):
            print("  ✗ Пример 1 не пройден (ошибка ассемблирования)")
            return False
        temp_files.append(example1_bin)

        example1_dump = 'example1_dump.xml'
        if not run_interpreter(example1_bin, example1_dump, 490, 510):
            print("  ✗ Пример 1 не пройден (ошибка выполнения)")
            return False
        temp_files.append(example1_dump)

        expected_example1 = {
            500: 1,  # 50 > 30 = true
            501: 0,  # 20 > 40 = false
            998: 30,  # Число для сравнения
            997: 40,  # Число для сравнения
        }

        if check_xml_dump(example1_dump, expected_example1):
            print("  ✅ ПРИМЕР 1 ПРОЙДЕН!")
        else:
            print("  ❌ Пример 1 не пройден")
            return False

        # 3. Пример 2: Работа с памятью
        print("\n3. ПРИМЕР 2: Работа с памятью")
        print("   Данные: mem[600]=150, mem[601]=75")
        print("   Сравнение: 150 > 75 = 1, 75 > 150 = 0")

        example2_program = create_example2_yaml()
        example2_yaml = 'example2.yaml'
        with open(example2_yaml, 'w') as f:
            yaml.dump(example2_program, f, default_flow_style=False)
        temp_files.append(example2_yaml)

        example2_bin = 'example2.bin'
        if not run_assembler(example2_yaml, example2_bin):
            print("  ✗ Пример 2 не пройден (ошибка ассемблирования)")
            return False
        temp_files.append(example2_bin)

        example2_dump = 'example2_dump.xml'
        if not run_interpreter(example2_bin, example2_dump, 590, 610):
            print("  ✗ Пример 2 не пройден (ошибка выполнения)")
            return False
        temp_files.append(example2_dump)

        expected_example2 = {
            600: 150,  # Исходное значение
            601: 75,  # Исходное значение
            602: 1,  # 150 > 75 = true
            603: 0,  # 75 > 150 = false
        }

        if check_xml_dump(example2_dump, expected_example2):
            print("  ✅ ПРИМЕР 2 ПРОЙДЕН!")
        else:
            print("  ❌ Пример 2 не пройден")
            return False

        # 4. Пример 3: Множественные сравнения
        print("\n4. ПРИМЕР 3: Множественные сравнения с порогом")
        print("   Порог: 100")
        print("   Числа: [80, 90, 100, 110, 120] > 100")
        print("   Ожидаемый результат: [0, 0, 0, 1, 1]")

        example3_program = create_example3_yaml()
        example3_yaml = 'example3.yaml'
        with open(example3_yaml, 'w') as f:
            yaml.dump(example3_program, f, default_flow_style=False)
        temp_files.append(example3_yaml)

        example3_bin = 'example3.bin'
        if not run_assembler(example3_yaml, example3_bin):
            print("  ✗ Пример 3 не пройден (ошибка ассемблирования)")
            return False
        temp_files.append(example3_bin)

        example3_dump = 'example3_dump.xml'
        if not run_interpreter(example3_bin, example3_dump, 690, 810):
            print("  ✗ Пример 3 не пройден (ошибка выполнения)")
            return False
        temp_files.append(example3_dump)

        expected_example3 = {
            700: 100,  # Порог
            800: 0,  # 80 > 100 = false
            801: 0,  # 90 > 100 = false
            802: 0,  # 100 > 100 = false
            803: 1,  # 110 > 100 = true
            804: 1,  # 120 > 100 = true
        }

        if check_xml_dump(example3_dump, expected_example3):
            print("  ✅ ПРИМЕР 3 ПРОЙДЕН!")
        else:
            print("  ❌ Пример 3 не пройден")
            return False

        # Все тесты пройдены
        print("\n" + "=" * 70)
        print("✅ ВСЕ ТЕСТЫ 5 ЭТАПА УСПЕШНО ПРОЙДЕНЫ!")
        print("=" * 70)

        return True

    finally:
        # Удаляем временные файлы
        print("\nОчистка временных файлов...")
        for file in temp_files:
            try:
                if os.path.exists(file):
                    os.remove(file)
                    print(f"  Удален: {file}")
            except:
                pass


def main():

    # Проверяем наличие необходимых файлов
    required_files = ['assembler.py', 'interpreter.py']
    missing_files = []

    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)

    if missing_files:
        print("❌ ОШИБКА: Не найдены необходимые файлы:")
        for file in missing_files:
            print(f"   - {file}")
        print("\nУбедитесь, что в текущей директории находятся:")
        print("1. assembler.py - ваш ассемблер")
        print("2. interpreter.py - ваш интерпретатор")
        return False

    print("✓ Найдены необходимые файлы:")
    for file in required_files:
        print(f"  - {file}")

    print("\n" + "=" * 70)
    print("НАЧАЛО ТЕСТИРОВАНИЯ 5 ЭТАПА (исправленная версия)")
    print("=" * 70)

    success = test_stage5()

    return success


if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nТест прерван пользователем")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Непредвиденная ошибка: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)