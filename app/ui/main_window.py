from __future__ import annotations

from typing import Optional, Any
from pathlib import Path
import json

from PySide6.QtCore import (
    Qt,
    QUrl,
    QPoint,
    QPointF,
    QRect,
    QSize,
    QPropertyAnimation,
    QEasingCurve,
)
from PySide6.QtGui import QDesktopServices, QColor, QPixmap, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QTreeWidget,
    QTreeWidgetItem,
    QLabel,
    QPushButton,
    QSplitter,
    QLineEdit,
    QMessageBox,
    QFileDialog,
    QMenu,
    QDialog,
    QDialogButtonBox,
    QPlainTextEdit,
    QFrame,
    QComboBox,
    QGraphicsDropShadowEffect,
    QLayout,
    QLayoutItem,
    QScrollArea,
    QSizePolicy,
    QListView,
)

from app.services.project_service import ProjectService, Project
from app.services.version_service import VersionService, Version
from app.services.resource_service import ResourceService, Resource


def _parse_metadata(metadata_json: str | None) -> dict[str, Any]:
    """解析版本 metadata_json，容错返回字典。"""
    if not metadata_json:
        return {}
    try:
        data = json.loads(metadata_json)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _light_stylesheet() -> str:
    return """
        QMainWindow {
            background-color: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 #f6f9ff, stop:1 #f1f6ff
            );
        }

        #HeaderBar {
            background-color: #ffffff;
            border-radius: 16px;
            border: 1px solid #e8eeff;
        }

        QFrame#CardFrame {
            background-color: #ffffff;
            border-radius: 18px;
            border: 1px solid #e8eeff;
        }

        QFrame#InnerCard {
            background-color: #f7f9ff;
            border-radius: 16px;
            border: 1px solid #e8eeff;
        }

        QLabel {
            color: #1f2933;
            font-size: 13px;
        }

        QLabel#PageTitle {
            font-size: 20px;
            font-weight: 800;
            color: #0f172a;
        }

        QLabel#PageSubtitle {
            color: #64748b;
        }

        QPushButton {
            background-color: #2f6bff;
            color: white;
            border-radius: 12px;
            padding: 9px 14px;
            border: none;
            font-weight: 600;
        }

        QPushButton:hover {
            background-color: #205cff;
        }

        QPushButton#ThemeToggleButton {
            background-color: #eef3ff;
            color: #334155;
            border: 1px solid #dbe4ff;
            font-weight: 600;
        }

        QPushButton#ThemeToggleButton:hover {
            background-color: #e6ecff;
        }

        QPushButton#NavButton {
            background-color: transparent;
            color: #334155;
            border: 1px solid transparent;
            padding: 8px 14px;
            border-radius: 999px;
            font-weight: 700;
        }

        QPushButton#NavButton:checked {
            background-color: #eef3ff;
            border: 1px solid #dbe4ff;
            color: #1d4ed8;
        }

        QPushButton#NavButton:hover {
            background-color: #f3f6ff;
        }

        QPushButton#GhostButton {
            background-color: #ffffff;
            color: #1d4ed8;
            border: 1px solid #dbe4ff;
            border-radius: 12px;
            padding: 9px 14px;
            font-weight: 700;
        }

        QPushButton#GhostButton:hover {
            background-color: #f3f6ff;
        }

        QPushButton#SmallPrimary {
            padding: 7px 12px;
            border-radius: 10px;
        }

        QPushButton#SmallGhost {
            background-color: #ffffff;
            color: #1d4ed8;
            border: 1px solid #dbe4ff;
            border-radius: 10px;
            padding: 7px 12px;
            font-weight: 700;
        }

        QPushButton#SmallGhost:hover {
            background-color: #f3f6ff;
        }

        QLabel#Chip {
            background-color: #eef3ff;
            color: #1d4ed8;
            border: 1px solid #dbe4ff;
            border-radius: 999px;
            padding: 4px 10px;
            font-weight: 800;
            font-size: 11px;
        }

        QLabel#MutedText {
            color: #64748b;
        }

        QLabel#IconBubble {
            background-color: #0f172a;
            color: #ffffff;
            border-radius: 14px;
            padding: 10px 12px;
            font-weight: 900;
        }

        QFrame#ProjectCard {
            background-color: #ffffff;
            border-radius: 18px;
            border: 1px solid #e8eeff;
        }

        QFrame#ProjectCard:hover {
            border: 1px solid #cfe0ff;
        }

        QLabel#ScreenshotThumb {
            background-color: #f7f9ff;
            border: 1px solid #e8eeff;
            border-radius: 14px;
        }

        QLabel#ScreenshotThumb:hover {
            border: 1px solid #2f6bff;
        }

        QListWidget, QTreeWidget, QLineEdit, QPlainTextEdit, QComboBox {
            background-color: #ffffff;
            border-radius: 14px;
            border: 1px solid #e8eeff;
            padding: 8px;
        }

        QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus {
            border: 1px solid #2f6bff;
            background-color: #ffffff;
        }

        QTreeWidget::item:selected, QListWidget::item:selected {
            background-color: #eaf1ff;
            color: #0f172a;
        }

        QHeaderView::section {
            background-color: #f7f9ff;
            color: #334155;
            border: none;
            padding: 6px 10px;
        }
    """


def _dark_stylesheet() -> str:
    return """
        QMainWindow {
            background-color: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 #0a1120, stop:1 #0b1630
            );
        }

        #HeaderBar {
            background-color: #0f172a;
            border-radius: 16px;
            border: 1px solid #243047;
        }

        QFrame#CardFrame {
            background-color: #0f172a;
            border-radius: 18px;
            border: 1px solid #243047;
        }

        QFrame#InnerCard {
            background-color: #101c33;
            border-radius: 16px;
            border: 1px solid #243047;
        }

        QLabel {
            color: #e5e7eb;
            font-size: 13px;
        }

        QLabel#PageTitle {
            font-size: 20px;
            font-weight: 800;
            color: #e5e7eb;
        }

        QLabel#PageSubtitle {
            color: #9aa7bd;
        }

        QPushButton {
            background-color: #60a5fa;
            color: #0b1220;
            border-radius: 12px;
            padding: 9px 14px;
            border: none;
            font-weight: 600;
        }

        QPushButton:hover {
            background-color: #3b82f6;
            color: #0b1220;
        }

        QPushButton#ThemeToggleButton {
            background-color: #111b2e;
            color: #e5e7eb;
            border: 1px solid #243047;
            font-weight: 600;
            border-radius: 12px;
        }

        QPushButton#ThemeToggleButton:hover {
            background-color: #162443;
        }

        QPushButton#NavButton {
            background-color: transparent;
            color: #cbd5e1;
            border: 1px solid transparent;
            padding: 8px 14px;
            border-radius: 999px;
            font-weight: 700;
        }

        QPushButton#NavButton:checked {
            background-color: #111b2e;
            border: 1px solid #243047;
            color: #93c5fd;
        }

        QPushButton#NavButton:hover {
            background-color: #0b1324;
        }

        QPushButton#GhostButton {
            background-color: #0f172a;
            color: #93c5fd;
            border: 1px solid #243047;
            border-radius: 12px;
            padding: 9px 14px;
            font-weight: 700;
        }

        QPushButton#GhostButton:hover {
            background-color: #101c33;
        }

        QPushButton#SmallPrimary {
            padding: 7px 12px;
            border-radius: 10px;
        }

        QPushButton#SmallGhost {
            background-color: #0f172a;
            color: #93c5fd;
            border: 1px solid #243047;
            border-radius: 10px;
            padding: 7px 12px;
            font-weight: 700;
        }

        QPushButton#SmallGhost:hover {
            background-color: #101c33;
        }

        QLabel#Chip {
            background-color: #111b2e;
            color: #93c5fd;
            border: 1px solid #243047;
            border-radius: 999px;
            padding: 4px 10px;
            font-weight: 800;
            font-size: 11px;
        }

        QLabel#MutedText {
            color: #9aa7bd;
        }

        QLabel#IconBubble {
            background-color: #0b1324;
            color: #e5e7eb;
            border-radius: 14px;
            padding: 10px 12px;
            font-weight: 900;
            border: 1px solid #243047;
        }

        QFrame#ProjectCard {
            background-color: #0f172a;
            border-radius: 18px;
            border: 1px solid #243047;
        }

        QFrame#ProjectCard:hover {
            border: 1px solid #37506f;
        }

        QLabel#ScreenshotThumb {
            background-color: #0b1324;
            border: 1px solid #243047;
            border-radius: 14px;
        }

        QLabel#ScreenshotThumb:hover {
            border: 1px solid #60a5fa;
        }

        QListWidget, QTreeWidget, QLineEdit, QPlainTextEdit, QComboBox {
            background-color: #0b1324;
            border-radius: 14px;
            border: 1px solid #243047;
            padding: 8px;
            color: #e5e7eb;
        }

        QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus {
            border: 1px solid #60a5fa;
            background-color: #0f172a;
        }

        QTreeWidget::item:selected, QListWidget::item:selected {
            background-color: #1e3a8a;
            color: #e5e7eb;
        }

        QHeaderView::section {
            background-color: #0b1324;
            color: #cbd5e1;
            border: none;
            padding: 6px 10px;
        }
    """


class FlowLayout(QLayout):
    def __init__(self, parent: QWidget | None = None, spacing: int = 16) -> None:
        super().__init__(parent)
        self._items: list[QLayoutItem] = []
        self._spacing = spacing
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item: QLayoutItem) -> None:
        self._items.append(item)

    def count(self) -> int:
        return len(self._items)

    def itemAt(self, index: int) -> QLayoutItem | None:
        if 0 <= index < len(self._items):
            return self._items[index]
        return None

    def takeAt(self, index: int) -> QLayoutItem | None:
        if 0 <= index < len(self._items):
            return self._items.pop(index)
        return None

    def expandingDirections(self) -> Qt.Orientations:
        return Qt.Orientations()

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        return self._do_layout(QRect(0, 0, width, 0), test_only=True)

    def setGeometry(self, rect: QRect) -> None:
        super().setGeometry(rect)
        self._do_layout(rect, test_only=False)

    def sizeHint(self) -> QSize:
        return self.minimumSize()

    def minimumSize(self) -> QSize:
        size = QSize()
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        left, top, right, bottom = self.getContentsMargins()
        size += QSize(left + right, top + bottom)
        return size

    def _do_layout(self, rect: QRect, test_only: bool) -> int:
        left, top, right, bottom = self.getContentsMargins()
        effective = rect.adjusted(left, top, -right, -bottom)
        x = effective.x()
        y = effective.y()
        line_height = 0

        for item in self._items:
            w = item.sizeHint().width()
            h = item.sizeHint().height()
            next_x = x + w + self._spacing
            if next_x - self._spacing > effective.right() and line_height > 0:
                x = effective.x()
                y = y + line_height + self._spacing
                next_x = x + w + self._spacing
                line_height = 0
            if not test_only:
                item.setGeometry(QRect(QPoint(x, y), item.sizeHint()))
            x = next_x
            line_height = max(line_height, h)

        return y + line_height - rect.y() + bottom


class HoverCardFrame(QFrame):
    def __init__(self, parent: QWidget | None = None, on_click=None) -> None:
        super().__init__(parent)
        self._on_click = on_click
        self._shadow = QGraphicsDropShadowEffect(self)
        self._shadow.setBlurRadius(16)
        self._shadow.setOffset(QPointF(0, 8))
        self._shadow.setColor(QColor(0, 0, 0, 90))
        self.setGraphicsEffect(self._shadow)
        self._anim_blur = QPropertyAnimation(self._shadow, b"blurRadius", self)
        self._anim_blur.setDuration(180)
        self._anim_blur.setEasingCurve(QEasingCurve.OutCubic)
        self._anim_offset = QPropertyAnimation(self._shadow, b"offset", self)
        self._anim_offset.setDuration(180)
        self._anim_offset.setEasingCurve(QEasingCurve.OutCubic)

    def _animate_shadow(self, blur: float, offset_y: float) -> None:
        self._anim_blur.stop()
        self._anim_offset.stop()
        self._anim_blur.setStartValue(self._shadow.blurRadius())
        self._anim_blur.setEndValue(blur)
        self._anim_offset.setStartValue(self._shadow.offset())
        self._anim_offset.setEndValue(QPointF(0, offset_y))
        self._anim_blur.start()
        self._anim_offset.start()

    def enterEvent(self, event) -> None:
        self._animate_shadow(26, 12)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._animate_shadow(16, 8)
        super().leaveEvent(event)

    def mousePressEvent(self, event) -> None:
        if self._on_click is not None:
            self._on_click()
        super().mousePressEvent(event)


class ProjectCard(QWidget):
    def __init__(self, project: Project, versions_count: int, on_open) -> None:
        super().__init__()
        self._project = project
        self._on_open = on_open

        outer = HoverCardFrame(on_click=self._handle_open)
        outer.setObjectName("ProjectCard")
        outer.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        outer.setMinimumSize(320, 240)
        outer.setMaximumSize(360, 260)

        outer_layout = QVBoxLayout(outer)
        outer_layout.setContentsMargins(16, 16, 16, 16)
        outer_layout.setSpacing(12)

        top_row = QHBoxLayout()
        icon = QLabel("AI")
        icon.setObjectName("IconBubble")
        top_row.addWidget(icon, 0, Qt.AlignLeft)
        top_row.addStretch()
        chip = QLabel("PROJECT")
        chip.setObjectName("Chip")
        top_row.addWidget(chip, 0, Qt.AlignRight)
        outer_layout.addLayout(top_row)

        title = QLabel(project.name)
        title.setObjectName("PageTitle")
        outer_layout.addWidget(title)

        desc = QLabel(project.description or "暂无描述")
        desc.setWordWrap(True)
        desc.setObjectName("MutedText")
        outer_layout.addWidget(desc)

        stats_row = QHBoxLayout()
        versions_chip = QLabel(f"版本：{versions_count}")
        versions_chip.setObjectName("Chip")
        stats_row.addWidget(versions_chip, 0, Qt.AlignLeft)
        stats_row.addStretch()
        outer_layout.addLayout(stats_row)

        outer_layout.addStretch()

        actions = QHBoxLayout()
        btn_open = QPushButton("进入")
        btn_open.setObjectName("SmallPrimary")
        btn_open.clicked.connect(self._handle_open)
        btn_new = QPushButton("新建版本")
        btn_new.setObjectName("SmallGhost")
        btn_new.clicked.connect(self._handle_new_version)
        actions.addWidget(btn_open)
        actions.addWidget(btn_new)
        outer_layout.addLayout(actions)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(outer)

    def _handle_open(self) -> None:
        self._on_open(self._project)

    def _handle_new_version(self) -> None:
        self._on_open(self._project)


class ScreenshotThumb(QLabel):
    def __init__(self, resource: Resource, size: QSize) -> None:
        super().__init__()
        self._resource = resource
        self.setObjectName("ScreenshotThumb")
        self.setFixedSize(size)
        self.setAlignment(Qt.AlignCenter)

        local_path = QUrl(resource.uri).toLocalFile()
        pixmap = QPixmap(local_path)
        if pixmap.isNull():
            self.setText("预览失败")
        else:
            scaled = pixmap.scaled(
                size,
                Qt.KeepAspectRatioByExpanding,
                Qt.SmoothTransformation,
            )
            self.setPixmap(scaled)

    def mousePressEvent(self, event) -> None:
        QDesktopServices.openUrl(QUrl(self._resource.uri))
        super().mousePressEvent(event)



class NewProjectDialog(QDialog):
    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.resize(560, 420)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("项目名称"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("例如：雅图仕 IDP 智能平台")
        layout.addWidget(self.name_edit)

        layout.addWidget(QLabel("项目描述（可选）"))
        self.desc_edit = QPlainTextEdit()
        self.desc_edit.setPlaceholderText("简要说明该项目的目标/范围/备注…")
        self.desc_edit.setMinimumHeight(160)
        layout.addWidget(self.desc_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _on_accept(self) -> None:
        if not self.name_edit.text().strip():
            QMessageBox.information(self, "提示", "项目名称不能为空。")
            return
        self.accept()

    def get_values(self) -> tuple[str, str | None]:
        name = self.name_edit.text().strip()
        desc = self.desc_edit.toPlainText().strip() or None
        return name, desc


class NewVersionDialog(QDialog):
    def __init__(self, parent: QWidget, title: str) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(560, 420)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("版本标题"))
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("例如：v1.0 / 登录页优化 / 方案B")
        layout.addWidget(self.title_edit)

        layout.addWidget(QLabel("备注（可选）"))
        self.notes_edit = QPlainTextEdit()
        self.notes_edit.setPlaceholderText("可以记录实现细节、风险点、回滚方案等…")
        self.notes_edit.setMinimumHeight(180)
        layout.addWidget(self.notes_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _on_accept(self) -> None:
        if not self.title_edit.text().strip():
            QMessageBox.information(self, "提示", "版本标题不能为空。")
            return
        self.accept()

    def get_values(self) -> tuple[str, str | None]:
        title = self.title_edit.text().strip()
        notes = self.notes_edit.toPlainText().strip() or None
        return title, notes


class UrlInputDialog(QDialog):
    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setWindowTitle("添加 URL 资源")
        self.resize(560, 220)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("URL"))
        self.url_edit = QLineEdit()
        self.url_edit.setPlaceholderText("https://...")
        layout.addWidget(self.url_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _on_accept(self) -> None:
        if not self.url_edit.text().strip():
            QMessageBox.information(self, "提示", "URL 不能为空。")
            return
        self.accept()

    def get_value(self) -> str:
        return self.url_edit.text().strip()


class CompareVersionsDialog(QDialog):
    """简单的资源级对比对话框。"""

    def __init__(
        self,
        parent: QWidget,
        version_a: Version,
        version_b: Version,
        resources_a: list[Resource],
        resources_b: list[Resource],
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"对比版本：{version_a.title}  ↔  {version_b.title}")
        self.resize(800, 500)

        layout = QVBoxLayout(self)

        meta_a = _parse_metadata(version_a.metadata_json)
        meta_b = _parse_metadata(version_b.metadata_json)

        def format_version_info(v: Version, meta: dict[str, Any]) -> str:
            lines = [
                f"标题：{v.title}",
                f"时间：{v.created_at}",
            ]
            if v.notes:
                lines.append(f"备注：{v.notes}")
            change = meta.get("change_summary")
            if change:
                lines.append(f"改动说明：{change}")
            module = meta.get("module")
            if module:
                lines.append(f"模块：{module}")
            tags = meta.get("tags") or []
            if isinstance(tags, list) and tags:
                lines.append(f"标签：{', '.join(tags)}")
            return "\n".join(lines)

        text = (
            "A 版本：\n"
            + format_version_info(version_a, meta_a)
            + "\n\nB 版本：\n"
            + format_version_info(version_b, meta_b)
        )
        info_label = QLabel(text)
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        splitter = QSplitter(Qt.Horizontal)

        from_left = QWidget()
        from_left_layout = QVBoxLayout(from_left)
        from_left_layout.addWidget(QLabel("仅在 A 中的资源"))
        self.list_only_a = QListWidget()
        from_left_layout.addWidget(self.list_only_a)

        middle = QWidget()
        middle_layout = QVBoxLayout(middle)
        middle_layout.addWidget(QLabel("A 与 B 中都存在的资源"))
        self.list_both = QListWidget()
        middle_layout.addWidget(self.list_both)

        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.addWidget(QLabel("仅在 B 中的资源"))
        self.list_only_b = QListWidget()
        right_layout.addWidget(self.list_only_b)

        splitter.addWidget(from_left)
        splitter.addWidget(middle)
        splitter.addWidget(right)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        splitter.setStretchFactor(2, 1)

        layout.addWidget(splitter)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok)
        buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)

        self._populate_lists(resources_a, resources_b)

    def _populate_lists(
        self, resources_a: list[Resource], resources_b: list[Resource]
    ) -> None:
        # 使用 (kind, display_name) 作为粗略 key
        def build_map(rs: list[Resource]) -> dict[tuple[str, str], Resource]:
            return {(r.kind, r.display_name): r for r in rs}

        map_a = build_map(resources_a)
        map_b = build_map(resources_b)

        keys_a = set(map_a.keys())
        keys_b = set(map_b.keys())

        only_a = keys_a - keys_b
        only_b = keys_b - keys_a
        both = keys_a & keys_b

        for key in sorted(only_a):
            r = map_a[key]
            self.list_only_a.addItem(f"[{r.kind}] {r.display_name}")

        for key in sorted(both):
            r = map_a[key]
            self.list_both.addItem(f"[{r.kind}] {r.display_name}")

        for key in sorted(only_b):
            r = map_b[key]
            self.list_only_b.addItem(f"[{r.kind}] {r.display_name}")


class MainWindow(QMainWindow):
    """主窗口：左项目/分支，中版本，右资源。"""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Anti-Hallucination - 本地 AI 版本管理器")

        self._current_project: Optional[Project] = None
        self._current_version: Optional[Version] = None
        self._versions_by_id: dict[int, Version] = {}
        self._resource_mode: str = "current"  # "current" or "branch"
        self._theme: str = self._load_theme()

        self._build_ui()
        self._fit_to_screen()
        self._apply_styles()
        self._load_projects()

    def _fit_to_screen(self) -> None:
        app = QApplication.instance()
        if app is None:
            return
        screen = app.primaryScreen()
        if screen is None:
            self.resize(1200, 700)
            return
        geo = screen.availableGeometry()
        width = min(1200, int(geo.width() * 0.95))
        height = min(700, int(geo.height() * 0.9))
        self.resize(max(980, width), max(620, height))

    def _apply_styles(self) -> None:
        app = QApplication.instance()
        if app is None:
            return
        qss = _dark_stylesheet() if self._theme == "dark" else _light_stylesheet()
        app.setStyleSheet(qss)
        self._sync_theme_button()

    def _load_theme(self) -> str:
        from PySide6.QtCore import QSettings

        settings = QSettings("AntiHallucination", "AntiHallucination")
        theme = settings.value("ui/theme", "light")
        return theme if theme in ("light", "dark") else "light"

    def _save_theme(self) -> None:
        from PySide6.QtCore import QSettings

        settings = QSettings("AntiHallucination", "AntiHallucination")
        settings.setValue("ui/theme", self._theme)

    def _toggle_theme(self) -> None:
        self._theme = "dark" if self._theme != "dark" else "light"
        self._save_theme()
        self._apply_styles()

    def _sync_theme_button(self) -> None:
        if not hasattr(self, "btn_theme_toggle"):
            return
        self.btn_theme_toggle.setText("切换明亮" if self._theme == "dark" else "切换暗黑")

    # UI 搭建
    def _build_ui(self) -> None:
        root_widget = QWidget()
        root_layout = QVBoxLayout(root_widget)
        root_layout.setContentsMargins(16, 16, 16, 16)
        root_layout.setSpacing(12)
        self.setCentralWidget(root_widget)

        header = QWidget()
        header.setObjectName("HeaderBar")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(12, 8, 12, 8)

        self.app_title_label = QLabel("Anti-Hallucination")
        self.app_subtitle_label = QLabel("本地 AI 版本管理器 / Web 化卡片风格")
        title_box = QVBoxLayout()
        title_box.addWidget(self.app_title_label)
        title_box.addWidget(self.app_subtitle_label)

        header_layout.addLayout(title_box)
        header_layout.addStretch()

        self.current_project_label = QLabel("未选择项目")
        self.current_project_label.setObjectName("MutedText")
        self.btn_theme_toggle = QPushButton("")
        self.btn_theme_toggle.setObjectName("ThemeToggleButton")
        self.btn_theme_toggle.clicked.connect(self._toggle_theme)
        header_layout.addWidget(self.btn_theme_toggle)
        header_layout.addWidget(self.current_project_label)

        root_layout.addWidget(header)
        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)
        root_layout.addWidget(splitter, 1)

        self.left_panel = self._build_dashboard_page()
        self.right_panel = self._build_project_page()

        splitter.addWidget(self.left_panel)
        splitter.addWidget(self.right_panel)
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 3)

    def _build_dashboard_page(self) -> QWidget:
        page = QFrame()
        page.setObjectName("CardFrame")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        head = QHBoxLayout()
        title_box = QVBoxLayout()
        title = QLabel("项目库")
        title.setObjectName("PageTitle")
        subtitle = QLabel("管理本地 AI 产物的项目与版本树")
        subtitle.setObjectName("PageSubtitle")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        head.addLayout(title_box)
        head.addStretch()
        self.dashboard_stat_chip = QLabel("0 项目")
        self.dashboard_stat_chip.setObjectName("Chip")
        head.addWidget(self.dashboard_stat_chip)
        layout.addLayout(head)

        toolbar = QHBoxLayout()
        self.project_filter_edit = QLineEdit()
        self.project_filter_edit.setPlaceholderText("搜索项目…")
        self.project_filter_edit.textChanged.connect(self._apply_project_filter)
        btn_new_project = QPushButton("新建项目")
        btn_new_project.setObjectName("GhostButton")
        btn_new_project.clicked.connect(self._on_new_project_clicked)
        toolbar.addWidget(self.project_filter_edit, 1)
        toolbar.addWidget(btn_new_project, 0)
        layout.addLayout(toolbar)

        self.project_scroll = QScrollArea()
        self.project_scroll.setWidgetResizable(True)
        self.project_scroll.setFrameShape(QFrame.NoFrame)
        container = QWidget()
        self.project_flow = FlowLayout(container, spacing=16)
        container.setLayout(self.project_flow)
        self.project_scroll.setWidget(container)
        layout.addWidget(self.project_scroll, 1)

        return page

    def _build_project_page(self) -> QWidget:
        page = QFrame()
        page.setObjectName("CardFrame")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        top = QHBoxLayout()
        self.project_page_title = QLabel("未选择项目")
        self.project_page_title.setObjectName("PageTitle")
        top.addWidget(self.project_page_title)
        top.addStretch()

        self.btn_new_root_version = QPushButton("创建根版本")
        self.btn_new_root_version.setObjectName("SmallGhost")
        self.btn_new_root_version.clicked.connect(self._on_new_root_version_clicked)
        self.btn_new_child_version = QPushButton("从当前版本分叉")
        self.btn_new_child_version.setObjectName("SmallGhost")
        self.btn_new_child_version.clicked.connect(self._on_new_child_version_clicked)
        self.btn_compare_versions = QPushButton("对比选中两个版本")
        self.btn_compare_versions.setObjectName("SmallGhost")
        self.btn_compare_versions.clicked.connect(self._on_compare_versions_clicked)
        top.addWidget(self.btn_new_root_version)
        top.addWidget(self.btn_new_child_version)
        top.addWidget(self.btn_compare_versions)
        layout.addLayout(top)

        body_scroll = QScrollArea()
        body_scroll.setWidgetResizable(True)
        body_scroll.setFrameShape(QFrame.NoFrame)
        layout.addWidget(body_scroll, 1)

        body_container = QWidget()
        body = QHBoxLayout(body_container)
        body.setSpacing(14)
        body_scroll.setWidget(body_container)

        left = QFrame()
        left.setObjectName("InnerCard")
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(16, 16, 16, 16)
        left_layout.setSpacing(10)

        left_head = QHBoxLayout()
        left_head.addWidget(QLabel("版本树"))
        left_head.addStretch()
        body.addWidget(left, 2)

        self.version_tree = QTreeWidget()
        self.version_tree.setHeaderLabels(["版本 / 时间"])
        self.version_tree.setSelectionMode(QTreeWidget.ExtendedSelection)
        self.version_tree.itemSelectionChanged.connect(self._on_version_selected)
        self.version_tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.version_tree.customContextMenuRequested.connect(self._on_version_context_menu)
        self.version_tree.setMinimumHeight(0)
        self.version_tree.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        left_layout.addLayout(left_head)
        left_layout.addWidget(self.version_tree, 1)

        right = QVBoxLayout()
        right.setSpacing(14)
        body.addLayout(right, 3)

        version_frame = QFrame()
        version_frame.setObjectName("InnerCard")
        v_layout = QVBoxLayout(version_frame)
        v_layout.setContentsMargins(16, 16, 16, 16)
        v_layout.setSpacing(10)

        v_title_row = QHBoxLayout()
        v_title_row.addWidget(QLabel("版本详情"))
        v_title_row.addStretch()
        self.btn_save_version_details = QPushButton("保存")
        self.btn_save_version_details.setObjectName("SmallPrimary")
        self.btn_save_version_details.clicked.connect(self._on_save_version_details_clicked)
        v_title_row.addWidget(self.btn_save_version_details)
        v_layout.addLayout(v_title_row)

        self.version_title_label = QLabel("未选择版本")
        self.version_time_label = QLabel("")
        self.version_time_label.setObjectName("MutedText")
        self.version_path_label = QLabel("")
        self.version_path_label.setObjectName("MutedText")
        self.version_notes_edit = QPlainTextEdit()
        self.version_notes_edit.setPlaceholderText("备注（可选）")
        self.version_notes_edit.setMinimumHeight(0)
        self.version_notes_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        v_layout.addWidget(self.version_title_label)
        v_layout.addWidget(self.version_time_label)
        v_layout.addWidget(self.version_path_label)
        v_layout.addWidget(self.version_notes_edit, 1)
        right.addWidget(version_frame, 2)

        meta_frame = QFrame()
        meta_frame.setObjectName("InnerCard")
        m_layout = QVBoxLayout(meta_frame)
        m_layout.setContentsMargins(16, 16, 16, 16)
        m_layout.setSpacing(10)

        m_layout.addWidget(QLabel("改动说明"))
        self.change_edit = QPlainTextEdit()
        self.change_edit.setPlaceholderText("这次版本主要改了什么？（可选）")
        self.change_edit.setMinimumHeight(0)
        self.change_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        m_layout.addWidget(self.change_edit)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("主要模块"))
        self.module_edit = QLineEdit()
        self.module_edit.setPlaceholderText("例如：首页 / 登录页 / 详情页（可选）")
        row1.addWidget(self.module_edit, 1)
        m_layout.addLayout(row1)

        row2 = QHBoxLayout()
        row2.addWidget(QLabel("标签"))
        self.tags_edit = QLineEdit()
        self.tags_edit.setPlaceholderText("逗号分隔，例如：布局A, 深色")
        row2.addWidget(self.tags_edit, 1)
        m_layout.addLayout(row2)

        right.addWidget(meta_frame, 2)

        screenshots_frame = QFrame()
        screenshots_frame.setObjectName("InnerCard")
        s_layout = QVBoxLayout(screenshots_frame)
        s_layout.setContentsMargins(16, 16, 16, 16)
        s_layout.setSpacing(10)

        s_head = QHBoxLayout()
        s_head.addWidget(QLabel("截图"))
        s_head.addStretch()
        self.btn_add_screenshot = QPushButton("添加截图")
        self.btn_add_screenshot.setObjectName("SmallGhost")
        self.btn_add_screenshot.clicked.connect(self._on_add_screenshot_clicked)
        s_head.addWidget(self.btn_add_screenshot)
        s_layout.addLayout(s_head)

        self.screenshot_list = QListWidget()
        self.screenshot_list.setViewMode(QListView.IconMode)
        self.screenshot_list.setFlow(QListView.LeftToRight)
        self.screenshot_list.setWrapping(False)
        self.screenshot_list.setResizeMode(QListView.Adjust)
        self.screenshot_list.setMovement(QListView.Static)
        self.screenshot_list.setIconSize(QSize(180, 112))
        self.screenshot_list.setSpacing(12)
        self.screenshot_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.screenshot_list.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.screenshot_list.setFixedHeight(156)
        self.screenshot_list.itemDoubleClicked.connect(self._on_screenshot_item_activated)
        s_layout.addWidget(self.screenshot_list, 1)

        right.addWidget(screenshots_frame, 1)

        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(14)
        right.addLayout(bottom_row, 2)

        timeline_frame = QFrame()
        timeline_frame.setObjectName("InnerCard")
        t_layout = QVBoxLayout(timeline_frame)
        t_layout.setContentsMargins(16, 16, 16, 16)
        t_layout.setSpacing(10)
        t_layout.addWidget(QLabel("分支时间线"))
        self.timeline_list = QListWidget()
        self.timeline_list.setMinimumHeight(0)
        self.timeline_list.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        t_layout.addWidget(self.timeline_list, 1)
        bottom_row.addWidget(timeline_frame, 1)

        resources_frame = QFrame()
        resources_frame.setObjectName("InnerCard")
        r_layout = QVBoxLayout(resources_frame)
        r_layout.setContentsMargins(16, 16, 16, 16)
        r_layout.setSpacing(10)

        r_head = QHBoxLayout()
        r_head.addWidget(QLabel("资源"))
        r_head.addStretch()
        self.resource_mode_combo = QComboBox()
        self.resource_mode_combo.addItem("仅当前版本", userData="current")
        self.resource_mode_combo.addItem("整条分支", userData="branch")
        self.resource_mode_combo.currentIndexChanged.connect(self._on_resource_mode_changed)
        r_head.addWidget(self.resource_mode_combo)
        r_layout.addLayout(r_head)

        r_buttons = QHBoxLayout()
        btn_add_file = QPushButton("导入文件")
        btn_add_file.setObjectName("SmallGhost")
        btn_add_file.clicked.connect(self._on_add_file_resource_clicked)
        btn_add_url = QPushButton("添加 URL")
        btn_add_url.setObjectName("SmallGhost")
        btn_add_url.clicked.connect(self._on_add_url_resource_clicked)
        r_buttons.addWidget(btn_add_file)
        r_buttons.addWidget(btn_add_url)
        r_layout.addLayout(r_buttons)

        self.resource_list = QListWidget()
        self.resource_list.itemDoubleClicked.connect(self._on_resource_activated)
        self.resource_list.setMinimumHeight(0)
        self.resource_list.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        r_layout.addWidget(self.resource_list, 1)
        bottom_row.addWidget(resources_frame, 1)

        return page

    # 数据加载
    def _load_projects(self) -> None:
        projects = ProjectService.list_projects()
        filter_text = self.project_filter_edit.text().strip().lower()
        total_count = len(projects)
        filtered_count = 0

        while self.project_flow.count():
            item = self.project_flow.takeAt(0)
            if item is None:
                break
            w = item.widget()
            if w is not None:
                w.setParent(None)

        for proj in projects:
            if filter_text and filter_text not in proj.name.lower():
                continue
            filtered_count += 1
            versions_count = len(VersionService.list_versions(proj.id))
            card = ProjectCard(proj, versions_count=versions_count, on_open=self._select_project)
            self.project_flow.addWidget(card)
        self.dashboard_stat_chip.setText(f"{filtered_count}/{total_count} 项目")

    def _select_project(self, proj: Project) -> None:
        self._current_project = proj
        self.current_project_label.setText(proj.name)
        self.project_page_title.setText(proj.name)
        self._load_versions_for_current_project()

    def _load_versions_for_current_project(self) -> None:
        self.version_tree.clear()
        self._current_version = None
        self.resource_list.clear()
        self._refresh_version_details_panel()

        if not self._current_project:
            return

        versions = VersionService.list_versions(self._current_project.id)
        # 构建 id -> 版本 与 children 映射
        id_to_version: dict[int, Version] = {v.id: v for v in versions}
        self._versions_by_id = id_to_version
        children_map: dict[int | None, list[Version]] = {}
        for v in versions:
            children_map.setdefault(v.parent_id, []).append(v)

        def add_children(parent_id: int | None, parent_item: QTreeWidgetItem | None):
            for v in children_map.get(parent_id, []):
                label = self._build_version_tree_label(v)
                item = QTreeWidgetItem([label])
                item.setData(0, Qt.UserRole, v)
                if parent_item is None:
                    self.version_tree.addTopLevelItem(item)
                else:
                    parent_item.addChild(item)
                add_children(v.id, item)

        add_children(None, None)
        self.version_tree.expandAll()

    def _load_resources_for_current_version(self) -> None:
        self.resource_list.clear()
        if not self._current_version:
            return

        versions: list[Version]
        if self._resource_mode == "branch":
            versions = self._get_path_to_root(self._current_version)
        else:
            versions = [self._current_version]

        for v in versions:
            if self._resource_mode == "branch":
                header_item = QListWidgetItem(f"—— {v.title} ({v.created_at}) ——")
                header_item.setFlags(Qt.ItemIsEnabled)
                self.resource_list.addItem(header_item)
            resources = ResourceService.list_resources(v.id)
            for res in resources:
                if res.kind == "screenshot":
                    continue
                label = f"[{res.kind}] {res.display_name}"
                item = QListWidgetItem(label)
                item.setData(Qt.UserRole, res)
                self.resource_list.addItem(item)

    def _clear_flow_widgets(self, flow: FlowLayout) -> None:
        while flow.count():
            item = flow.takeAt(0)
            if item is None:
                break
            w = item.widget()
            if w is not None:
                w.setParent(None)

    def _load_screenshots_for_current_version(self) -> None:
        if not hasattr(self, "screenshot_list"):
            return
        self.screenshot_list.clear()
        if not self._current_project or not self._current_version:
            return
        screenshots = ResourceService.list_screenshots(self._current_version.id)
        for res in screenshots:
            local_path = QUrl(res.uri).toLocalFile()
            pixmap = QPixmap(local_path)
            icon = QIcon(pixmap) if not pixmap.isNull() else QIcon()
            item = QListWidgetItem(icon, res.display_name)
            item.setData(Qt.UserRole, res)
            self.screenshot_list.addItem(item)

    def _on_screenshot_item_activated(self, item) -> None:
        res: Resource = item.data(Qt.UserRole)
        QDesktopServices.openUrl(QUrl(res.uri))

    # 事件处理
    def _apply_project_filter(self, _: str) -> None:
        self._load_projects()

    def _on_new_project_clicked(self) -> None:
        dlg = NewProjectDialog(self)
        if dlg.exec() != QDialog.Accepted:
            return
        name, desc = dlg.get_values()
        ProjectService.create_project(name=name, description=desc)
        self._load_projects()

    def _on_new_root_version_clicked(self) -> None:
        if not self._current_project:
            QMessageBox.information(self, "提示", "请先选择一个项目。")
            return
        dlg = NewVersionDialog(self, title="创建根版本")
        if dlg.exec() != QDialog.Accepted:
            return
        title, notes = dlg.get_values()
        VersionService.create_root_version(
            project_id=self._current_project.id,
            title=title,
            notes=notes,
            metadata_json=None,
        )
        self._load_versions_for_current_project()

    def _on_new_child_version_clicked(self) -> None:
        if not self._current_project:
            QMessageBox.information(self, "提示", "请先选择一个项目。")
            return
        if not self._current_version:
            QMessageBox.information(self, "提示", "请先选择一个作为父节点的版本。")
            return
        dlg = NewVersionDialog(self, title="从当前版本分叉")
        if dlg.exec() != QDialog.Accepted:
            return
        title, notes = dlg.get_values()
        VersionService.create_child_version(
            project_id=self._current_project.id,
            parent_id=self._current_version.id,
            title=title,
            notes=notes,
            metadata_json=None,
        )
        self._load_versions_for_current_project()

    def _on_version_selected(self) -> None:
        items = self.version_tree.selectedItems()
        if not items:
            self._current_version = None
            self.resource_list.clear()
            if hasattr(self, "screenshot_flow"):
                self._clear_flow_widgets(self.screenshot_flow)
            self._refresh_version_details_panel()
            return
        # 使用最后选中的项作为“当前版本”
        ver: Version = items[-1].data(0, Qt.UserRole)
        self._current_version = ver
        self._refresh_version_details_panel()
        self._load_screenshots_for_current_version()
        self._load_resources_for_current_version()

    def _on_add_screenshot_clicked(self) -> None:
        if not self._current_project or not self._current_version:
            QMessageBox.information(self, "提示", "请先选择项目和版本。")
            return
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择截图",
            "",
            "图片 (*.png *.jpg *.jpeg *.bmp *.gif *.webp);;所有文件 (*.*)",
        )
        if not file_path:
            return
        ResourceService.add_screenshot_resource(
            project_id=self._current_project.id,
            version_id=self._current_version.id,
            source_path=Path(file_path),
        )
        self._load_screenshots_for_current_version()

    def _on_add_file_resource_clicked(self) -> None:
        if not self._current_project or not self._current_version:
            QMessageBox.information(self, "提示", "请先选择项目和版本。")
            return
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择文件", "", "所有文件 (*.*)"
        )
        if not file_path:
            return
        ResourceService.add_file_resource(
            project_id=self._current_project.id,
            version_id=self._current_version.id,
            source_path=Path(file_path),
        )
        self._load_resources_for_current_version()

    def _on_add_url_resource_clicked(self) -> None:
        if not self._current_project or not self._current_version:
            QMessageBox.information(self, "提示", "请先选择项目和版本。")
            return
        dlg = UrlInputDialog(self)
        if dlg.exec() != QDialog.Accepted:
            return
        url = dlg.get_value()
        ResourceService.add_url_resource(
            project_id=self._current_project.id,
            version_id=self._current_version.id,
            url=url,
        )
        self._load_resources_for_current_version()

    def _on_resource_activated(self, item) -> None:
        res: Resource = item.data(Qt.UserRole)
        if res.kind in ("file", "screenshot"):
            QDesktopServices.openUrl(QUrl(res.uri))
        elif res.kind == "url":
            QDesktopServices.openUrl(QUrl(res.uri))
        else:
            QMessageBox.information(self, "资源", f"暂不支持直接打开该类型资源：{res.kind}")

    def _build_metadata_json(
        self, change_summary: str, module: str, tags_str: str
    ) -> str | None:
        """根据用户输入构建 metadata_json，用于记录改动说明/模块/标签。"""
        meta: dict[str, Any] = {}
        if change_summary and change_summary.strip():
            meta["change_summary"] = change_summary.strip()
        if module and module.strip():
            meta["module"] = module.strip()
        if tags_str and tags_str.strip():
            tags = [t.strip() for t in tags_str.split(",") if t.strip()]
            if tags:
                meta["tags"] = tags
        return json.dumps(meta, ensure_ascii=False) if meta else None

    def _build_version_tree_label(self, v: Version) -> str:
        """根据版本及其 metadata 构建在树中的显示文本。"""
        meta = _parse_metadata(v.metadata_json)
        parts: list[str] = []
        module = meta.get("module")
        if module:
            parts.append(f"[{module}]")
        parts.append(v.title)
        change = meta.get("change_summary")
        if change:
            parts.append(f"- {change}")
        title_part = " ".join(parts)
        return f"{title_part}  ({v.created_at})"

    def _on_version_context_menu(self, pos: QPoint) -> None:
        item = self.version_tree.itemAt(pos)
        if item is None:
            return
        ver: Version = item.data(0, Qt.UserRole)
        menu = QMenu(self)
        act_delete = menu.addAction("删除该版本（仅叶子节点）")
        action = menu.exec_(self.version_tree.mapToGlobal(pos))
        if action == act_delete:
            # 仅允许删除没有子节点的版本
            if item.childCount() > 0:
                QMessageBox.information(
                    self,
                    "无法删除",
                    "该版本存在子版本，只能先删除所有子版本后再删除它。",
                )
                return
            from app.services.version_service import VersionService

            ok = VersionService.delete_version_if_leaf(ver.id)
            if not ok:
                QMessageBox.information(
                    self,
                    "无法删除",
                    "该版本存在子版本，只能先删除所有子版本后再删除它。",
                )
                return
            self._load_versions_for_current_project()

    def _on_compare_versions_clicked(self) -> None:
        items = self.version_tree.selectedItems()
        if len(items) != 2:
            QMessageBox.information(self, "提示", "请在版本树中选择恰好两个版本进行对比。")
            return
        ver_a: Version = items[0].data(0, Qt.UserRole)
        ver_b: Version = items[1].data(0, Qt.UserRole)

        resources_a = ResourceService.list_resources(ver_a.id)
        resources_b = ResourceService.list_resources(ver_b.id)

        dlg = CompareVersionsDialog(
            self,
            version_a=ver_a,
            version_b=ver_b,
            resources_a=resources_a,
            resources_b=resources_b,
        )
        dlg.exec()

    def _get_path_to_root(self, version: Version) -> list[Version]:
        """从根到当前版本的路径（包含自身）。"""
        path: list[Version] = []
        current: Optional[Version] = version
        while current is not None:
            path.append(current)
            parent_id = current.parent_id
            current = self._versions_by_id.get(parent_id) if parent_id is not None else None
        path.reverse()
        return path

    def _refresh_version_details_panel(self) -> None:
        """根据当前选中版本刷新右侧详情和时间线。"""
        if not self._current_version:
            self.version_title_label.setText("未选择版本")
            self.version_time_label.setText("")
            self.version_path_label.setText("")
            self.version_notes_edit.setPlainText("")
            self.change_edit.setPlainText("")
            self.module_edit.setText("")
            self.tags_edit.setText("")
            self.timeline_list.clear()
            if hasattr(self, "screenshot_flow"):
                self._clear_flow_widgets(self.screenshot_flow)
            return

        v = self._current_version
        self.version_title_label.setText(v.title)
        self.version_time_label.setText(v.created_at)

        path = self._get_path_to_root(v)
        self.version_path_label.setText(" / ".join(p.title for p in path))

        self.version_notes_edit.setPlainText(v.notes or "")

        meta = _parse_metadata(v.metadata_json)
        self.change_edit.setPlainText(meta.get("change_summary", ""))
        self.module_edit.setText(meta.get("module", ""))
        tags = meta.get("tags") or []
        if isinstance(tags, list):
            self.tags_edit.setText(", ".join(tags))
        else:
            self.tags_edit.setText("")

        self._refresh_timeline(path)

    def _refresh_timeline(self, path: list[Version]) -> None:
        """刷新分支时间线列表。"""
        self.timeline_list.clear()
        for idx, v in enumerate(path, start=1):
            meta = _parse_metadata(v.metadata_json)
            change = meta.get("change_summary") or ""
            text = f"{idx}. {v.title}"
            if change:
                text += f" - {change}"
            item = QListWidgetItem(text)
            self.timeline_list.addItem(item)

    def _on_resource_mode_changed(self, _: int) -> None:
        mode = self.resource_mode_combo.currentData()
        self._resource_mode = mode or "current"
        self._load_resources_for_current_version()

    def _on_save_version_details_clicked(self) -> None:
        if not self._current_version:
            QMessageBox.information(self, "提示", "请先选择一个版本。")
            return
        notes = self.version_notes_edit.toPlainText().strip() or None
        metadata_json = self._build_metadata_json(
            self.change_edit.toPlainText(),
            self.module_edit.text(),
            self.tags_edit.text(),
        )
        VersionService.update_version_details(
            version_id=self._current_version.id,
            notes=notes,
            metadata_json=metadata_json,
        )
        # 更新内存中的版本数据
        self._current_version.notes = notes
        self._current_version.metadata_json = metadata_json
        self._versions_by_id[self._current_version.id] = self._current_version

        # 更新树节点文本与详情面板
        items = self.version_tree.selectedItems()
        if items:
            label = self._build_version_tree_label(self._current_version)
            items[-1].setText(0, label)
        self._refresh_version_details_panel()

