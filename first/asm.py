#!/usr/bin/env python3
"""
Ассемблер для УВМ (вариант 12)
Этап 1: Перевод YAML в промежуточное представление
"""

import yaml
import argparse
import sys

# Коды операций из спецификации
OPCODES = {
    'load_const': 89,
    'read_mem': 42,
    'write_mem': 33,
    'gt': 72,
}


def parse_command(cmd):
    """Парсинг одной команды из YAML -> внутреннее представление"""
    op = cmd['op']

    if op == 'load_const':
        # Проверяем диапазон константы (29 бит = до 2^29-1)
        value = cmd['value']
        if not (0 <= value < 2 ** 29):
            raise ValueError(f"Константа {value} вне диапазона (0-2^29-1)")
        return {
            'op': op,
            'A': OPCODES[op],
            'B': value,
        }

    elif op in ('read_mem', 'write_mem', 'gt'):
        addr = cmd['addr']
        # Адрес 11 бит = до 2047
        if not (0 <= addr < 2 ** 11):
            raise ValueError(f"Адрес {addr} вне диапазона (0-2047)")
        return {
            'op': op,
            'A': OPCODES[op],
            'B': addr,
        }

    else:
        raise ValueError(f"Неизвестная операция: {op}")


def yaml_to_ir(yaml_path):
    """Чтение YAML и преобразование в промежуточное представление"""
    with open(yaml_path, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)

    if 'commands' not in data:
        raise ValueError("YAML должен содержать ключ 'commands'")

    ir = []
    for idx, cmd in enumerate(data['commands']):
        try:
            ir.append(parse_command(cmd))
        except Exception as e:
            print(f"Ошибка в команде {idx}: {e}")
            sys.exit(1)

    return ir


def print_test_output(ir):
    """Вывод промежуточного представления в формате полей A и B"""
    print("Промежуточное представление:")
    print("-" * 40)
    for idx, cmd in enumerate(ir):
        print(f"Команда {idx}: {cmd['op']}")
        print(f"  A = {cmd['A']} (0x{cmd['A']:02X})")
        print(f"  B = {cmd['B']} (0x{cmd['B']:04X})")
        print()


def main():
    parser = argparse.ArgumentParser(
        description='Ассемблер УВМ (вариант 12) - Этап 1'
    )
    parser.add_argument(
        'input',
        help='Путь к YAML-файлу с программой'
    )
    parser.add_argument(
        '-o', '--output',
        help='Путь к выходному бинарному файлу (для этапа 2)',
        default=None
    )
    parser.add_argument(
        '-t', '--test',
        action='store_true',
        help='Режим тестирования: вывод промежуточного представления'
    )

    args = parser.parse_args()

    # 1. Чтение и преобразование YAML -> IR
    try:
        ir = yaml_to_ir(args.input)
    except FileNotFoundError:
        print(f"Файл не найден: {args.input}")
        sys.exit(1)
    except yaml.YAMLError as e:
        print(f"Ошибка парсинга YAML: {e}")
        sys.exit(1)

    # 2. В режиме тестирования выводим IR
    if args.test:
        print_test_output(ir)

        # Проверяем соответствие тестовым данным из спецификации
        print("Проверка тестовых последовательностей:")
        test_data = [
            (89, 257, "load_const"),
            (42, 371, "read_mem"),
            (33, 705, "write_mem"),
            (72, 395, "gt"),
        ]

        for expected_a, expected_b, op_name in test_data:
            found = False
            for cmd in ir:
                if cmd['op'] == op_name:
                    if cmd['A'] == expected_a and cmd['B'] == expected_b:
                        print(f"  ✓ {op_name}: A={expected_a}, B={expected_b}")
                        found = True
                        break
            if not found:
                print(f"  ✗ {op_name}: не найдена или не совпадает")

    # 3. Сохраняем IR для следующего этапа (опционально)
    if args.output:
        # Здесь на этапе 1 просто сохраняем IR как текстовый файл
        # На этапе 2 будем писать бинарные данные
        with open(args.output + '.ir', 'w') as f:
            for cmd in ir:
                f.write(f"{cmd['op']} {cmd['A']} {cmd['B']}\n")
        print(f"IR сохранён в {args.output}.ir")

    print(f"Успешно! Обработано {len(ir)} команд.")


if __name__ == '__main__':
    main()