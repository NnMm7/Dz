"""Транслятор дерева разбора в Python-объекты и JSON."""

import json
import re

from lark import Tree, Token
from .errors import SemanticError

EVAL_RE = re.compile(r"\$([^$]*)\$")
OP_RE = re.compile(r"\+|-|abs")

class Translator:
    """Преобразует дерево разбора в структуры данных Python."""

    def __init__(self):
        """Инициализирует таблицу констант."""
        self.constants = {}
        self.result = {}

    def translate(self, tree):
        """Транслирует дерево в словарь верхнего уровня."""
        for stmt in tree.children:
            self._handle_statement(stmt)
        return self.result

    def _handle_statement(self, stmt):
        """Обрабатывает один оператор."""
        if not isinstance(stmt, Tree):
            return
        if stmt.data == "const_stmt":
            self._handle_const(stmt)
        elif stmt.data == "assignment_stmt":
            self._handle_assignment(stmt)

    def _handle_const(self, node):
        """Обрабатывает объявление константы."""
        name_tok, value_node = node.children[0], node.children[1]
        self.constants[str(name_tok)] = self._eval_value(value_node)

    def _handle_assignment(self, node):
        """Обрабатывает присваивание в верхний уровень."""
        name_tok, value_node = node.children[0], node.children[1]
        self.result[str(name_tok)] = self._eval_value(value_node)

    def _eval_value(self, node):
        """Вычисляет значение узла."""
        if isinstance(node, Tree):
            if node.data == "value":
                return self._eval_value(node.children[0])
            handler = getattr(self, f"_eval_{node.data}", None)
            if handler is None:
                raise SemanticError(f"Неизвестный тип значения: {node.data}")
            return handler(node)
        return self._eval_token(node)

    def _eval_token(self, tok):
        """Преобразует токен в значение."""
        text = str(tok)
        if tok.type == "NUMBER":
            return int(text, 16)
        if tok.type == "NAME":
            return self._lookup(text)
        if tok.type == "EVAL":
            return self._eval_postfix(text)
        return text

    def _eval_number(self, node):
        """Вычисляет числовой литерал."""
        return int(str(node.children[0]), 16)

    def _eval_array(self, node):
        """Вычисляет массив."""
        return [self._eval_value(ch) for ch in node.children]

    def _eval_dict(self, node):
        """Вычисляет словарь struct."""
        result = {}
        for pair in node.children:
            key_tok, val_node = pair.children[0], pair.children[1]
            result[str(key_tok)] = self._eval_value(val_node)
        return result

    def _eval_pair(self, node):
        """Вычисляет пару ключ=значение."""
        key_tok, val_node = node.children[0], node.children[1]
        return str(key_tok), self._eval_value(val_node)

    def _eval_eval_expr(self, node):
        """Вычисляет постфиксное выражение $...$."""
        return self._eval_postfix(str(node.children[0]))

    def _eval_postfix(self, text):
        """Вычисляет постфиксное выражение вида $A 1 +$."""
        match = EVAL_RE.match(text)
        if not match:
            raise SemanticError(f"Неверное выражение: {text}")
        inner = match.group(1).strip()
        if not inner:
            raise SemanticError("Пустое константное выражение")
        tokens = self._split_postfix(inner)
        return self._run_postfix(tokens)

    @staticmethod
    def _split_postfix(inner):
        """Разбивает внутренность $...$ на токены."""
        return OP_RE.findall(inner) if False else _tokenize_postfix(inner)

    def _run_postfix(self, tokens):
        """Выполняет постфиксную программу."""
        stack = []
        for tok in tokens:
            if tok == "+":
                self._apply_binary(stack, "+")
            elif tok == "-":
                self._apply_binary(stack, "-")
            elif tok == "abs":
                self._apply_abs(stack)
            elif _NUMBER_RE.fullmatch(tok):
                stack.append(int(tok, 16))
            else:
                stack.append(self._lookup(tok))
        if len(stack) != 1:
            raise SemanticError("Неверное постфиксное выражение")
        return stack[0]

    @staticmethod
    def _apply_binary(stack, op):
        """Применяет бинарную операцию."""
        if len(stack) < 2:
            raise SemanticError(f"Недостаточно операндов для '{op}'")
        b = stack.pop()
        a = stack.pop()
        stack.append(a + b if op == "+" else a - b)

    @staticmethod
    def _apply_abs(stack):
        """Применяет унарную операцию abs."""
        if not stack:
            raise SemanticError("Недостаточно операндов для 'abs'")
        stack.append(abs(stack.pop()))

    def _lookup(self, name):
        """Ищет значение имени в таблице констант."""
        if name not in self.constants:
            raise SemanticError(f"Неизвестная константа: {name}")
        return self.constants[name]

def _tokenize_postfix(inner):
    """Токенизирует внутренность $...$ на имена, числа и операторы."""
    tokens = []
    i = 0
    while i < len(inner):
        ch = inner[i]
        if ch.isspace():
            i += 1
            continue
        if ch in "+-":
            tokens.append(ch)
            i += 1
            continue
        if inner.startswith("abs", i) and _is_word_boundary(inner, i + 3):
            tokens.append("abs")
            i += 3
            continue
        number = _NUMBER_RE.match(inner, i)
        if number:
            tokens.append(number.group(0))
            i = number.end()
            continue
        name = _NAME_RE.match(inner, i)
        if not name:
            raise SemanticError(f"Неверный токен: {inner[i:]!r}")
        tokens.append(name.group(0))
        i = name.end()
    return tokens

def _is_word_boundary(text, index):
    """Проверяет, что после index нет буквы/цифры/подчёркивания."""
    if index >= len(text):
        return True
    return not (text[index].isalnum() or text[index] == "_")

_NAME_RE = re.compile(r"[_A-Z][_a-zA-Z0-9]*")
_NUMBER_RE = re.compile(r"0[xX][0-9a-fA-F]+")

def translate_to_json(tree):
    """Транслирует дерево в JSON-строку."""
    translator = Translator()
    result = translator.translate(tree)
    return json.dumps(result, ensure_ascii=False, indent=2)