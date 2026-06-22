@echo off
REM Easy launcher for the Plane MCP server using the project's virtual env.
REM Double-click this file, or run:  start.bat

cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [plane-mcp] .venv not found. Create it first:
    echo     uv venv  ^&^&  uv pip install -e .
    echo   or:
    echo     python -m venv .venv  ^&^&  .venv\Scripts\python -m pip install -e .
    pause
    exit /b 1
)

".venv\Scripts\python.exe" "%~dp0run.py" %*
