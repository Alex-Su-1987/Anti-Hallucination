@echo off
REM 开发环境启动脚本：双击即可运行当前源码版本

cd /d "%~dp0"
where pythonw >nul 2>nul
if %errorlevel%==0 (
  pythonw -m app.main
) else (
  python -m app.main
)

