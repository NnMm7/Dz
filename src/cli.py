"""Инструмент командной строки для трансляции конфигураций в JSON."""

import argparse
import sys

from .parser import parse
from .translator import translate_to_json
from .errors import ConfigError

def build_arg_parser():
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="config2json",
        description="Преобразует учебный конфигурационный язык в JSON",
    )
    parser.add_argument(
        "-o", "--output",
        required=True,
        help="Путь к выходному JSON-файлу",
    )
    return parser

def main(argv=None):
    """Точка входа CLI.

    Returns:
        int: код возврата (0 — успех, 1 — ошибка).
    """
    args = build_arg_parser().parse_args(argv)
    text = sys.stdin.read()
    try:
        tree = parse(text)
        json_text = translate_to_json(tree)
    except ConfigError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    with open(args.output, "w", encoding="utf-8") as fp:
        fp.write(json_text)
    print(f"Результат записан в {args.output}")
    return 0

if __name__ == "__main__":
    sys.exit(main())