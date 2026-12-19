@echo off
chcp 65001 >nul
setlocal

set "PROJECT_ROOT=%~dp0"
if "%PROJECT_ROOT:~-1%"=="\" set "PROJECT_ROOT=%PROJECT_ROOT:~0,-1%"

set "SRC_DIR=%PROJECT_ROOT%\src"
if not exist "%SRC_DIR%\main.py" (
    echo [ERROR] Не найден %SRC_DIR%\main.py
    pause
    exit /b 1
)

set "PYTHON_EXE="
if exist "%PROJECT_ROOT%\.venv\Scripts\python.exe" set "PYTHON_EXE=%PROJECT_ROOT%\.venv\Scripts\python.exe"
if not defined PYTHON_EXE if exist "%PROJECT_ROOT%\venv\Scripts\python.exe" set "PYTHON_EXE=%PROJECT_ROOT%\venv\Scripts\python.exe"
if not defined PYTHON_EXE (
    where python >nul 2>&1 && set "PYTHON_EXE=python"
)
if not defined PYTHON_EXE (
    where py >nul 2>&1 && set "PYTHON_EXE=py -3"
)
if not defined PYTHON_EXE (
    echo [ERROR] Python не найден. Установите Python 3 или создайте .venv.
    pause
    exit /b 1
)

set "PYTHONPATH=%SRC_DIR%;%PYTHONPATH%"
set "KIVY_NO_CONSOLELOG=0"

pushd "%SRC_DIR%"
%PYTHON_EXE% main.py
set "EXIT_CODE=%ERRORLEVEL%"
popd

if not "%EXIT_CODE%"=="0" (
    echo.
    echo [ERROR] Игра завершилась с кодом %EXIT_CODE%.
    pause
)

endlocal
exit /b %EXIT_CODE%
