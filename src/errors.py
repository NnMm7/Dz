"""Модуль с классами ошибок трансляции."""


class ConfigError(Exception):
    """Базовое исключение конфигурационного языка."""


class SyntaxError(ConfigError):
    """Синтаксическая ошибка во входном тексте."""

    def __init__(self, message, line=None, column=None):
        """Инициализирует ошибку с указанием позиции."""
        self.line = line
        self.column = column
        self.message = message
        super().__init__(self._format())

    def _format(self):
        """Формирует строковое представление ошибки."""
        if self.line is not None:
            return f"Синтаксическая ошибка (строка {self.line}, " \
                   f"позиция {self.column}): {self.message}"
        return f"Синтаксическая ошибка: {self.message}"


class SemanticError(ConfigError):
    """Семантическая ошибка (например, необъявленная константа)."""