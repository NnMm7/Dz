"""Тесты парсера."""

import pytest

from src.parser import parse
from src.errors import SyntaxError as ConfigSyntaxError

def test_parse_empty():
    """Пустой ввод допустим."""
    tree = parse("")
    assert tree is not None

def test_parse_simple_const():
    """Объявление константы."""
    tree = parse("const A = 0x10;")
    assert tree is not None

def test_parse_array():
    """Массив."""
    tree = parse("X = (0x1, 0x2, 0x3);")
    assert tree is not None

def test_parse_struct():
    """Словарь struct."""
    text = "S = struct { A = 0x1, B = 0x2 };"
    tree = parse(text)
    assert tree is not None

def test_parse_comment_rem():
    """Однострочный комментарий."""
    tree = parse("REM комментарий\nX = 0x1;")
    assert tree is not None

def test_parse_comment_multiline():
    """Многострочный комментарий."""
    tree = parse("/#\nмногострочный\n#/\nX = 0x1;")
    assert tree is not None

def test_parse_eval_expr():
    """Постфиксное выражение."""
    tree = parse("Y = $A 1 +$;")
    assert tree is not None

def test_parse_invalid_raises():
    """Синтаксическая ошибка выбрасывается."""
    with pytest.raises(ConfigSyntaxError):
        parse("const = 0x1;")