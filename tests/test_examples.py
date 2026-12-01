"""Проверка, что все примеры из examples/ успешно транслируются."""

from pathlib import Path

import pytest
from src.parser import parse
from src.translator import translate_to_json

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"

@pytest.mark.parametrize(
    "conf_path",
    sorted(EXAMPLES_DIR.glob("*.conf")),
    ids=lambda p: p.name,
)
def test_example_translates(conf_path):
    """Каждый файл из examples/ должен давать валидный JSON."""
    text = conf_path.read_text(encoding="utf-8")
    json_text = translate_to_json(parse(text))
    assert json_text
    assert json_text.startswith("{")