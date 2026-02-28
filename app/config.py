import sys
from pathlib import Path


def _detect_base_dir() -> Path:
    """
    检测应用运行的根目录：
    - 开发模式：使用源码所在目录的上一级（项目根目录）
    - 打包为 exe（PyInstaller）后：使用可执行文件所在目录
    """
    if getattr(sys, "frozen", False):
        # PyInstaller 打包后的可执行文件路径
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


BASE_DIR = _detect_base_dir()

# 数据目录（存放 SQLite 数据库和各类资源文件）
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "app.db"

# 资源根目录（所有本地文件型资源统一放这里）
RESOURCES_DIR = DATA_DIR / "artifacts"


def ensure_directories() -> None:
    """确保数据目录和资源目录存在。"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    RESOURCES_DIR.mkdir(parents=True, exist_ok=True)

