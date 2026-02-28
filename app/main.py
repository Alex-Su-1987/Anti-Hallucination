from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from app.config import ensure_directories
from app.models.db import get_connection
from app.ui.main_window import MainWindow


def main() -> None:
    """应用入口。"""
    # 确保数据目录与数据库初始化
    ensure_directories()
    _ = get_connection()

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

