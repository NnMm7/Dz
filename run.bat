@echo off
setlocal
set DIR=%~dp0
set PYTHONPATH=%DIR%
python -m src.cli %*