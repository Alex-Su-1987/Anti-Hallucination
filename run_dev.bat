@echo off
REM 开发环境启动脚本：双击即可运行当前源码版本

cd /d "%~dp0"

echo 正在启动程序...
python -m app.main

if %errorlevel% neq 0 (
    echo.
    echo 程序运行出错，请检查以上错误信息。
    pause
)
