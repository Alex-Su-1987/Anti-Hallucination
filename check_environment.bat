@echo off
echo Anti-Hallucination 环境检查工具
echo ================================
echo.

echo 1. 检查 Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python 未安装
    echo    请安装 Python 3.10+: https://www.python.org/downloads/
) else (
    echo ✅ Python 已安装
    python --version
)

echo.
echo 2. 检查 PySide6...
python -c "import PySide6; print('✅ PySide6 版本:', PySide6.__version__)" 2>nul
if errorlevel 1 (
    echo ❌ PySide6 未安装
    echo    请执行: pip install PySide6
)

echo.
echo 3. 检查项目结构...
if exist "app\main.py" (
    echo ✅ 项目结构完整
) else (
    echo ❌ 项目文件缺失
    echo    请确保下载完整项目
)

echo.
echo 4. 尝试运行测试...
python -c "print('✅ Python 环境正常')" 2>nul
if errorlevel 1 (
    echo ❌ Python 环境异常
)

echo.
echo ================================
echo 检查完成！
echo.
echo 如果所有检查都通过 ✅，可以：
echo 1. 双击 run_dev.bat 运行项目
echo 2. 或执行: python -m app.main
echo.
echo 如果有 ❌ 错误，请先解决。
echo.
pause