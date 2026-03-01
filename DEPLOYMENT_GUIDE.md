# Anti-Hallucination 项目部署指南

## 问题描述
从 GitHub 下载的项目在其他电脑上不能运行，但在本机可以运行。

## 根本原因
1. **Python 环境缺失** - 其他电脑没有安装 Python
2. **依赖包缺失** - 没有安装 PySide6 等依赖
3. **环境配置不同** - Python 版本、路径等差异

## 解决方案

### 方案一：创建可执行文件（推荐）
将项目打包成 `.exe` 文件，无需 Python 环境。

#### 步骤：
1. **在本机安装依赖**（如果尚未安装）：
   ```bash
   pip install -r requirements.txt
   ```
   或
   ```bash
   pip install pyinstaller PySide6
   ```

2. **运行打包脚本**：
   ```bash
   build_exe.bat
   ```
   或手动执行：
   ```bash
   pyinstaller --noconfirm --onefile --windowed --name AntiHallucination app/main.py
   ```

3. **获取可执行文件**：
   - 打包完成后，在 `dist/` 目录中找到 `AntiHallucination.exe`
   - 将此文件复制到其他电脑即可运行

#### 可执行文件特点：
- ✅ 无需 Python 环境
- ✅ 双击即可运行
- ✅ 包含所有依赖
- ✅ 可复制到任何 Windows 电脑

### 方案二：提供完整安装包
创建包含所有依赖的安装包。

#### 创建安装包步骤：
1. 创建 `install.bat` 安装脚本
2. 包含 Python 安装器或便携版 Python
3. 包含依赖包 wheel 文件
4. 自动配置环境

### 方案三：详细安装指南
为其他用户提供详细的安装步骤。

## 快速部署脚本

### 1. 一键打包脚本
```batch
@echo off
echo Anti-Hallucination 打包工具
echo ============================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误：Python 未安装
    echo 请先安装 Python 3.10+
    pause
    exit /b 1
)

REM 安装依赖
echo 安装依赖包...
pip install pyinstaller PySide6

REM 打包
echo 开始打包...
pyinstaller --noconfirm --onefile --windowed --name AntiHallucination app/main.py

if exist "dist\AntiHallucination.exe" (
    echo.
    echo ✅ 打包成功！
    echo 可执行文件：dist\AntiHallucination.exe
) else (
    echo.
    echo ❌ 打包失败
)

pause
```

### 2. 用户安装脚本（给其他电脑用）
```batch
@echo off
echo Anti-Hallucination 安装工具
echo ============================
echo.

if exist "AntiHallucination.exe" (
    echo 找到可执行文件，正在启动...
    start AntiHallucination.exe
) else (
    echo 错误：未找到 AntiHallucination.exe
    echo 请确保已下载完整项目文件
)

pause
```

## 项目结构说明
```
Anti-Hallucination/
├── app/                    # 源代码
│   ├── main.py            # 主程序入口
│   ├── ui/                # 用户界面
│   ├── models/            # 数据模型
│   └── services/          # 业务逻辑
├── data/                  # 数据文件（首次运行自动创建）
├── dist/                  # 打包后的可执行文件（打包后生成）
├── build_exe.bat          # 打包脚本
├── run_dev.bat            # 开发环境启动脚本
├── requirements.txt       # Python 依赖
└── README.md              # 项目说明
```

## 常见问题解决

### Q1: 运行时报错 "Python was not found"
**原因**：电脑没有安装 Python
**解决**：
1. 安装 Python 3.10+ 或
2. 使用打包好的 `.exe` 文件

### Q2: 运行时报错 "No module named 'PySide6'"
**原因**：没有安装依赖包
**解决**：
```bash
pip install PySide6
```

### Q3: 打包时出错
**原因**：pyinstaller 配置问题
**解决**：
1. 更新 pyinstaller：`pip install --upgrade pyinstaller`
2. 使用管理员权限运行
3. 检查 Python 版本兼容性

### Q4: 可执行文件太大
**原因**：包含 Python 解释器和所有依赖
**解决**：这是正常现象，`.exe` 文件通常 50-100MB

## 最佳实践

1. **开发环境**：使用 `run_dev.bat` 启动
2. **测试环境**：使用 Python 直接运行
3. **生产环境**：使用打包的 `.exe` 文件
4. **版本控制**：只提交源代码，不提交 `dist/` 和 `build/` 目录

## 自动化部署流程

建议设置 GitHub Actions 自动打包，每次提交后自动生成 `.exe` 文件并发布到 Releases。

## 联系方式
如有部署问题，请检查：
1. Python 版本是否为 3.10+
2. 依赖包是否安装完整
3. 系统是否为 Windows 10/11

---
*文档更新：2026-03-01*