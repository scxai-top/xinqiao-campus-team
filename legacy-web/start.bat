@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Please install with: uv venv --python 3.12 ^&^& uv pip install --python .venv\Scripts\python.exe -e .
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m xinqiao.launch
pause
