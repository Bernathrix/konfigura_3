#!/usr/bin/env python3
"""
Ассемблер для УВМ (вариант 12)
Этап 1: Перевод YAML в промежуточное представление
Этап 2: Формирование машинного кода
"""

import yaml
import argparse
import sys
from typing import List, Dict, Tuple

# Коды операций из спецификации
OPCODES = {
    'load_const': 89,
    'read_mem': 42,
    'write_mem': 33,
    'gt': 72,
}


def parse_command(cmd: Dict) -> Dict:
    """Парсинг одной команды из YAML -> внутреннее представление"""
    op = cmd['op']

    if op == 'load_const':
        value = cmd['value']
        if not (0 <= value < 2 ** 29):
            raise ValueError(f"Константа {value} вне диапазона (0-2^29-1)")
        return {
            'op': op,
            'A': OPCODES[op],
            'B': value,
            'size': 5
        }

    elif op in ('read_mem', 'write_mem', 'gt'):
        addr = cmd['addr']
        if not (0 <= addr < 2 ** 11):
            raise ValueError(f"Адрес {addr} вне диапазона (0-2047)")
        return {
            'op': op,
            'A': OPCODES[op],
            'B': addr,
            'size': 5
        }

    else:
        raise ValueError(f"Неизвестная операция: {op}")


def yaml_to_ir(yaml_path: str) -> List[Dict]:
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


def pack_command(cmd: Dict) -> bytes:
    """
    Упаковка команды в бинарный формат (5 байт)

    Формат команды:
    - A: биты 0-6 (7 бит)
    - B: биты 7-35 (29 бит) для load_const
    - B: биты 7-17 (11 бит) для остальных команд

    Все команды имеют размер 5 байт (40 бит)
    """
    # Маска для 7 бит поля A
    a_bits = cmd['A'] & 0x7F  # 0x7F = 0b1111111

    if cmd['op'] == 'load_const':
        # Константа 29 бит
        b_bits = cmd['B'] & 0x1FFFFFFF  # 0x1FFFFFFF = 29 бит

        # Формирование 5 байт:
        # Байт 0: A[0:7]
        # Байт 1: B[0:8]
        # Байт 2: B[8:16]
        # Байт 3: B[16:24]
        # Байт 4: B[24:29] (старшие 5 бит) + остальные 3 бита = 0

        byte0 = a_bits
        byte1 = (b_bits >> 0) & 0xFF
        byte2 = (b_bits >> 8) & 0xFF
        byte3 = (b_bits >> 16) & 0xFF
        byte4 = (b_bits >> 24) & 0x1F  # Только 5 бит

    else:
        # Адрес 11 бит
        b_bits = cmd['B'] & 0x7FF  # 0x7FF = 0b11111111111

        # Формирование 5 байт:
        # Байт 0: A[0:7]
        # Байт 1: B[0:8]
        # Байт 2: B[8:11] (младшие 3 бита) + остальные 5 бит = 0
        # Байт 3: 0
        # Байт 4: 0

        byte0 = a_bits
        byte1 = (b_bits >> 0) & 0xFF
        byte2 = (b_bits >> 8) & 0x07  # Только 3 бита
        byte3 = 0
        byte4 = 0

    return bytes([byte0, byte1, byte2, byte3, byte4])


def assemble(ir: List[Dict]) -> bytes:
    """Преобразование промежуточного представления в машинный код"""
    binary_data = b''
    for cmd in ir:
        binary_data += pack_command(cmd)
    return binary_data


def print_test_output(ir: List[Dict]):
    """Вывод промежуточного представления в формате полей A и B"""
    print("Промежуточное представление:")
    print("-" * 40)
    for idx, cmd in enumerate(ir):
        print(f"Команда {idx}: {cmd['op']}")
        print(f"  A = {cmd['A']} (0x{cmd['A']:02X})")
        print(f"  B = {cmd['B']} (0x{cmd['B']:04X})")
        print()


def print_binary_output(binary_data: bytes):
    """Вывод бинарного представления в тестовом формате"""
    print("Бинарное представление:")
    print("-" * 40)

    for i in range(0, len(binary_data), 5):
        chunk = binary_data[i:i + 5]
        if len(chunk) < 5:
            break

        hex_str = ", ".join(f"0x{b:02X}" for b in chunk)
        print(f"Команда {i // 5}: [{hex_str}]")


def verify_test_sequences(binary_data: bytes) -> bool:
    """Проверка соответствия тестовым последовательностям из спецификации"""
    print("\nПроверка тестовых последовательностей:")
    print("-" * 40)

    # Тестовые данные из спецификации
    test_sequences = [
        (89, 257, [0x59, 0x80, 0x00, 0x00, 0x00], "load_const"),
        (42, 371, [0xAA, 0xB9, 0x00, 0x00, 0x00], "read_mem"),
        (33, 705, [0xA1, 0x60, 0x01, 0x00, 0x00], "write_mem"),
        (72, 395, [0xC8, 0xC5, 0x00, 0x00, 0x00], "gt"),
    ]

    all_correct = True
    commands = [binary_data[i:i + 5] for i in range(0, len(binary_data), 5)]

    for expected_a, expected_b, expected_bytes, op_name in test_sequences:
        found = False
        for cmd_bytes in commands:
            if list(cmd_bytes) == expected_bytes:
                print(f"  ✓ {op_name}: совпадает с {[hex(b) for b in expected_bytes]}")
                found = True
                break

        if not found:
            print(f"  ✗ {op_name}: не найдена ожидаемая последовательность")
            all_correct = False

    return all_correct


def main():
    parser = argparse.ArgumentParser(
        description='Ассемблер УВМ (вариант 12) - Этапы 1 и 2'
    )
    parser.add_argument(
        'input',
        help='Путь к YAML-файлу с программой'
    )
    parser.add_argument(
        '-o', '--output',
        help='Путь к выходному бинарному файлу',
        default='program.bin'
    )
    parser.add_argument(
        '-t', '--test',
        action='store_true',
        help='Режим тестирования: вывод промежуточного и бинарного представления'
    )
    parser.add_argument(
        '-s', '--show-size',
        action='store_true',
        help='Вывести размер сгенерированного файла'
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

    # 2. Преобразование IR -> бинарный код
    binary_data = assemble(ir)

    # 3. Сохранение бинарного файла
    with open(args.output, 'wb') as f:
        f.write(binary_data)

    # 4. Вывод информации
    if args.test:
        print_test_output(ir)
        print_binary_output(binary_data)
        verify_test_sequences(binary_data)

    if args.show_size or args.test:
        print(f"\nРазмер файла '{args.output}': {len(binary_data)} байт")
        print(f"Количество команд: {len(ir)}")

    print(f"\nУспешно! Сгенерирован файл: {args.output}")


if __name__ == '__main__':
    main()