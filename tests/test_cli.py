"""Тесты CLI."""

import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

def _run_cli(text, output_path):
    """Запускает CLI как модуль."""
    env = {"PYTHONPATH": str(PROJECT_ROOT)}
    return subprocess.run(
        [sys.executable, "-m", "src.cli", "-o", str(output_path)],
        input=text,
        text=True,
        capture_output=True,
        env=env,
        check=False,
    )

def test_cli_success(tmp_path):
    """Успешная трансляция."""
    output = tmp_path / "out.json"
    proc = _run_cli("X = 0x1;", output)
    assert proc.returncode == 0
    assert json.loads(output.read_text()) == {"X": 1}

def test_cli_error(tmp_path):
    """Синтаксическая ошибка даёт код возврата 1."""
    output = tmp_path / "out.json"
    proc = _run_cli("const = ;", output)
    assert proc.returncode == 1