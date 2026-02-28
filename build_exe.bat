@echo off
REM 简单的一键打包脚本：生成 AntiHallucination.exe
REM 需要先安装依赖：pip install -r requirements.txt

pyinstaller --noconfirm --onefile --windowed --name AntiHallucination app/main.py

echo.
echo 打包完成，如果没有报错，你可以在 dist\\AntiHallucination.exe 中找到可执行文件。
pause

