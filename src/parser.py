"""Парсер учебного конфигурационного языка на базе Lark."""

from pathlib import Path
from lark import Lark
from .errors import SyntaxError as ConfigSyntaxError

GRAMMAR_PATH = Path(__file__).parent / "grammar.lark"

def _build_parser():
    """Создаёт LALR-парсер из файла грамматики."""
    grammar_text = GRAMMAR_PATH.read_text(encoding="utf-8")
    return Lark(grammar_text, parser="lalr", propagate_positions=True)

_PARSER = _build_parser()

def parse(text):
    """Разбирает текст конфигурации и возвращает дерево разбора."""
    try:
        return _PARSER.parse(text)
    except Exception as exc:
        raise _convert_error(exc) from exc

def _convert_error(exc):
    """Преобразует исключение Lark в нашу ошибку."""
    line = getattr(exc, "line", None)
    column = getattr(exc, "column", None)
    message = str(exc).split("\n")[0]
    return ConfigSyntaxError(message, line, column)