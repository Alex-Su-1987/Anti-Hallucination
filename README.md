# Anti-Hallucination - 本地 AI 版本管理器

本项目是一个纯本地运行的桌面应用，用来管理各种 AI 生成成果（图片、视频、代码、原型文件、HTML 等）的「版本树」和「分支」。

核心特性：
- 管理多个「项目」（如一个产品、一个客户需求）
- 为每个项目维护版本树与分支（类似 Git）
- 在每个版本节点下挂载任意类型的资源（本地文件、URL、备注等）
- 完全本地运行，不直接调用任何在线大模型 API

## 运行环境

- Python 3.10+（推荐）
- Windows 10/11

## 安装依赖

```bash
pip install -r requirements.txt
```

## 启动应用

```bash
python -m app.main
```

首次启动会在 `data/` 目录下自动创建 SQLite 数据库和必要的子目录。

## 打包为 Windows 可执行文件（.exe）

如果你希望像普通软件一样，直接双击一个 `.exe` 启动应用，可以按下面步骤打包：

1. 安装打包工具（已在 `requirements.txt` 中包含 `pyinstaller`，如果还没安装依赖，先执行）：

```bash
pip install -r requirements.txt
```

2. 在项目根目录执行打包命令：

```bash
pyinstaller --noconfirm --onefile --windowed --name AntiHallucination app/main.py
```

3. 命令完成后，会在 `dist/` 目录下生成：

- `dist/AntiHallucination.exe`

你可以：

- 直接双击 `AntiHallucination.exe` 启动应用；
- 或者把 `AntiHallucination.exe` 和（可选的）`data/` 目录一起复制到其他位置，继续使用原有的数据。

