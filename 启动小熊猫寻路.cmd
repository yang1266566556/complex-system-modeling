@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

if exist "D:\anaconda\python.exe" (
    "D:\anaconda\python.exe" "%~dp0experiments\experiment_5_panda_gridworld.py" --gui-only
    goto :after
)

set "DEMO_PYTHON="
for /f "delims=" %%P in ('python -c "import sys; print(sys.executable)" 2^>nul') do set "DEMO_PYTHON=%%P"
if defined DEMO_PYTHON goto launch

for /f "delims=" %%P in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do set "DEMO_PYTHON=%%P"
if defined DEMO_PYTHON goto launch

echo 未在 PATH 中找到 python，也未找到 py 启动器或 D:\anaconda\python.exe。
pause
exit /b 1

:launch
"%DEMO_PYTHON%" "%~dp0experiments\experiment_5_panda_gridworld.py" --gui-only

:after
if errorlevel 1 (
    echo.
    echo 启动失败。可先运行：python -m tkinter
    pause
    exit /b 1
)
