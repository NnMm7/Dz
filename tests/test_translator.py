"""Тесты транслятора."""

import json
import pytest

from src.parser import parse
from src.translator import translate_to_json
from src.errors import SemanticError

def _translate(text):
    """Вспомогательная функция трансляции."""
    return json.loads(translate_to_json(parse(text)))

def test_number_conversion():
    """Число в hex переводится в int."""
    result = _translate("X = 0xFF;")
    assert result == {"X": 255}

def test_array_conversion():
    """Массив преобразуется в список."""
    result = _translate("X = (0x1, 0x2);")
    assert result == {"X": [1, 2]}

def test_struct_conversion():
    """Struct преобразуется в объект JSON."""
    result = _translate("X = struct { A = 0x1, B = 0x2 };")
    assert result == {"X": {"A": 1, "B": 2}}

def test_nested_struct():
    """Вложенный struct."""
    text = "X = struct { A = struct { B = 0x1 } };"
    result = _translate(text)
    assert result == {"X": {"A": {"B": 1}}}

def test_const_and_eval():
    """Константа и выражение."""
    text = "const A = 0x10; X = $A 0x1 +$;"
    result = _translate(text)
    assert result == {"X": 17}

def test_const_subtraction():
    """Вычитание."""
    text = "const A = 0x10; X = $A 0x3 -$;"
    result = _translate(text)
    assert result == {"X": 13}

def test_const_abs():
    """abs()."""
    text = "const A = 0x2; X = $A 0x5 - abs$;"
    result = _translate(text)
    assert result == {"X": 3}

def test_unknown_constant():
    """Неизвестная константа вызывает ошибку."""
    with pytest.raises(SemanticError):
        _translate("X = $UNKNOWN$;")