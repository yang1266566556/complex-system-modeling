@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
set "DEMO_PYTHON="

rem 优先使用 Windows Python 启动器登记的解释器。
for /f "delims=" %%P in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do set "DEMO_PYTHON=%%P"
if defined DEMO_PYTHON goto launch

rem 也支持已安装但未登记到启动器的用户版 Python。
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python*") do (
    if exist "%%~fD\python.exe" set "DEMO_PYTHON=%%~fD\python.exe"
)
if defined DEMO_PYTHON goto launch

rem 某些应用会重定向 LOCALAPPDATA；同时检查用户目录中的标准安装位置。
for /d %%D in ("%USERPROFILE%\AppData\Local\Programs\Python\Python*") do (
    if exist "%%~fD\python.exe" set "DEMO_PYTHON=%%~fD\python.exe"
)
if defined DEMO_PYTHON goto launch

rem 最后查找 PATH 中带有 Tkinter 标准库的 Python。
for /f "delims=" %%P in ('where python 2^>nul') do (
    if exist "%%~dpPLib\tkinter\__init__.py" set "DEMO_PYTHON=%%P"
)
if defined DEMO_PYTHON goto launch

echo 未找到可用的 Python。请安装 Python 3，并保留 Tcl/Tk 组件。
echo 安装后重新双击此文件，或在终端运行 python gridworld_demo.py。
pause
exit /b 1

:launch
"%DEMO_PYTHON%" "%~dp0gridworld_demo.py"
if errorlevel 1 (
    echo.
    echo 启动失败。请检查上方错误；可用 python -m tkinter 检查图形组件。
    pause
    exit /b 1
)
