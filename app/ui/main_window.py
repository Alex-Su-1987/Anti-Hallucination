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
    QSettings,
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
from app.ui.styles import get_modern_stylesheet


def _parse_metadata(metadata_json: str | None) -> dict[str, Any]:
    """解析版本 metadata_json，容错返回字典。"""
    if not metadata_json:
        return {}
    try:
        data = json.loads(metadata_json)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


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
        self._shadow.setBlurRadius(20)
        self._shadow.setOffset(QPointF(0, 4))
        self._shadow.setColor(QColor(148, 163, 184, 80)) # Slate-400 with opacity
        self.setGraphicsEffect(self._shadow)
        self._anim_blur = QPropertyAnimation(self._shadow, b"blurRadius", self)
        self._anim_blur.setDuration(150)
        self._anim_blur.setEasingCurve(QEasingCurve.OutQuad)
        self._anim_offset = QPropertyAnimation(self._shadow, b"offset", self)
        self._anim_offset.setDuration(150)
        self._anim_offset.setEasingCurve(QEasingCurve.OutQuad)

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
        self._animate_shadow(30, 8)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._animate_shadow(20, 4)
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
        outer.setMinimumSize(300, 220)
        outer.setMaximumSize(340, 240)

        outer_layout = QVBoxLayout(outer)
        outer_layout.setContentsMargins(20, 20, 20, 20)
        outer_layout.setSpacing(12)

        # Header: Icon + Chip
        top_row = QHBoxLayout()
        icon_label = QLabel("🚀") # Simple icon
        icon_label.setStyleSheet("font-size: 24px;")
        top_row.addWidget(icon_label, 0, Qt.AlignLeft)
        top_row.addStretch()
        
        chip = QLabel("PROJECT")
        chip.setObjectName("ChipPrimary")
        top_row.addWidget(chip, 0, Qt.AlignRight)
        outer_layout.addLayout(top_row)

        # Title & Desc
        title = QLabel(project.name)
        title.setObjectName("CardTitle")
        title.setWordWrap(True)
        outer_layout.addWidget(title)

        desc_text = project.description or "暂无描述"
        if len(desc_text) > 40:
            desc_text = desc_text[:38] + "..."
        desc = QLabel(desc_text)
        desc.setWordWrap(True)
        desc.setObjectName("CardDesc")
        outer_layout.addWidget(desc)

        # Footer: Versions + Actions
        outer_layout.addStretch()
        
        stats_row = QHBoxLayout()
        versions_chip = QLabel(f"{versions_count} 个版本")
        versions_chip.setObjectName("Chip")
        stats_row.addWidget(versions_chip)
        stats_row.addStretch()
        
        btn_open = QPushButton("进入")
        btn_open.setObjectName("PrimaryButton")
        btn_open.setCursor(Qt.PointingHandCursor)
        btn_open.clicked.connect(self._handle_open)
        stats_row.addWidget(btn_open)
        
        outer_layout.addLayout(stats_row)

        root = QVBoxLayout(self)
        root.setContentsMargins(4, 4, 4, 4) # Margin for shadow
        root.addWidget(outer)

    def _handle_open(self) -> None:
        self._on_open(self._project)


class NewProjectDialog(QDialog):
    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setWindowTitle("新建项目")
        self.resize(500, 380)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)

        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        layout.addWidget(QLabel("项目名称", objectName="SectionTitle"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("例如：雅图仕 IDP 智能平台")
        layout.addWidget(self.name_edit)

        layout.addWidget(QLabel("项目描述（可选）", objectName="SectionTitle"))
        self.desc_edit = QPlainTextEdit()
        self.desc_edit.setPlaceholderText("简要说明该项目的目标/范围/备注…")
        self.desc_edit.setMinimumHeight(120)
        layout.addWidget(self.desc_edit)

        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        btn_cancel = QPushButton("取消")
        btn_cancel.setObjectName("GhostButton")
        btn_cancel.clicked.connect(self.reject)
        
        btn_ok = QPushButton("创建项目")
        btn_ok.setObjectName("PrimaryButton")
        btn_ok.clicked.connect(self._on_accept)
        
        buttons_layout.addWidget(btn_cancel)
        buttons_layout.addWidget(btn_ok)
        layout.addLayout(buttons_layout)

    def _on_accept(self) -> None:
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "提示", "项目名称不能为空。")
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
        self.resize(500, 400)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)

        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        layout.addWidget(QLabel("版本标题", objectName="SectionTitle"))
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("例如：v1.0 / 登录页优化 / 方案B")
        layout.addWidget(self.title_edit)

        layout.addWidget(QLabel("备注（可选）", objectName="SectionTitle"))
        self.notes_edit = QPlainTextEdit()
        self.notes_edit.setPlaceholderText("可以记录实现细节、风险点、回滚方案等…")
        self.notes_edit.setMinimumHeight(140)
        layout.addWidget(self.notes_edit)

        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        btn_cancel = QPushButton("取消")
        btn_cancel.setObjectName("GhostButton")
        btn_cancel.clicked.connect(self.reject)
        
        btn_ok = QPushButton("确定")
        btn_ok.setObjectName("PrimaryButton")
        btn_ok.clicked.connect(self._on_accept)
        
        buttons_layout.addWidget(btn_cancel)
        buttons_layout.addWidget(btn_ok)
        layout.addLayout(buttons_layout)

    def _on_accept(self) -> None:
        if not self.title_edit.text().strip():
            QMessageBox.warning(self, "提示", "版本标题不能为空。")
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
        self.resize(400, 180)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)

        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        layout.addWidget(QLabel("URL 地址", objectName="SectionTitle"))
        self.url_edit = QLineEdit()
        self.url_edit.setPlaceholderText("https://example.com/...")
        layout.addWidget(self.url_edit)

        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        btn_cancel = QPushButton("取消")
        btn_cancel.setObjectName("GhostButton")
        btn_cancel.clicked.connect(self.reject)
        
        btn_ok = QPushButton("添加")
        btn_ok.setObjectName("PrimaryButton")
        btn_ok.clicked.connect(self._on_accept)
        
        buttons_layout.addWidget(btn_cancel)
        buttons_layout.addWidget(btn_ok)
        layout.addLayout(buttons_layout)

    def _on_accept(self) -> None:
        if not self.url_edit.text().strip():
            QMessageBox.warning(self, "提示", "URL 不能为空。")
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
        self.setWindowTitle(f"对比版本")
        self.resize(900, 600)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)

        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(24, 24, 24, 24)

        # Header Info
        info_frame = QFrame()
        info_frame.setObjectName("CardFrame")
        info_layout = QHBoxLayout(info_frame)
        
        def create_v_info(v: Version):
            w = QWidget()
            l = QVBoxLayout(w)
            l.setContentsMargins(0,0,0,0)
            t = QLabel(v.title)
            t.setStyleSheet("font-weight: bold; font-size: 16px;")
            d = QLabel(f"{v.created_at}")
            d.setObjectName("MutedText")
            l.addWidget(t)
            l.addWidget(d)
            return w

        info_layout.addWidget(create_v_info(version_a))
        info_layout.addWidget(QLabel("↔", styleSheet="font-size: 24px; color: #94a3b8;"))
        info_layout.addWidget(create_v_info(version_b))
        layout.addWidget(info_frame)

        # Splitter
        splitter = QSplitter(Qt.Horizontal)

        def create_list_section(title, color):
            w = QWidget()
            l = QVBoxLayout(w)
            l.setContentsMargins(0,0,0,0)
            lbl = QLabel(title)
            lbl.setStyleSheet(f"color: {color}; font-weight: 600; margin-bottom: 8px;")
            lst = QListWidget()
            l.addWidget(lbl)
            l.addWidget(lst)
            return w, lst

        left_w, self.list_only_a = create_list_section("仅在版本 A", "#ef4444") # Red-500
        mid_w, self.list_both = create_list_section("共有资源", "#3b82f6") # Blue-500
        right_w, self.list_only_b = create_list_section("仅在版本 B", "#10b981") # Emerald-500

        splitter.addWidget(left_w)
        splitter.addWidget(mid_w)
        splitter.addWidget(right_w)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        splitter.setStretchFactor(2, 1)

        layout.addWidget(splitter, 1)

        # Footer
        btn_close = QPushButton("关闭")
        btn_close.setObjectName("GhostButton")
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close, 0, Qt.AlignRight)

        self._populate_lists(resources_a, resources_b)

    def _populate_lists(
        self, resources_a: list[Resource], resources_b: list[Resource]
    ) -> None:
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
        self.setWindowTitle("Anti-Hallucination")

        self._current_project: Optional[Project] = None
        self._current_version: Optional[Version] = None
        self._versions_by_id: dict[int, Version] = {}
        self._resource_mode: str = "current"  # "current" or "branch"
        self._theme: str = self._load_theme()

        self._apply_styles()
        self._build_ui()
        self._fit_to_screen()
        self._load_projects()

    def _fit_to_screen(self) -> None:
        app = QApplication.instance()
        if app is None:
            return
        screen = app.primaryScreen()
        if screen is None:
            self.resize(1280, 800)
            return
        geo = screen.availableGeometry()
        width = min(1366, int(geo.width() * 0.95))
        height = min(820, int(geo.height() * 0.9))
        self.resize(max(1024, width), max(700, height))

    def _load_theme(self) -> str:
        settings = QSettings("AntiHallucination", "AntiHallucination")
        theme = settings.value("ui/theme", "light")
        return theme if theme in ("light", "dark") else "light"

    def _save_theme(self) -> None:
        settings = QSettings("AntiHallucination", "AntiHallucination")
        settings.setValue("ui/theme", self._theme)

    def _toggle_theme(self) -> None:
        self._theme = "dark" if self._theme != "dark" else "light"
        self._save_theme()
        self._apply_styles()
        self._update_theme_button_icon()

    def _update_theme_button_icon(self) -> None:
        if hasattr(self, "btn_theme_toggle"):
            icon_text = "🌙" if self._theme == "light" else "☀️"
            self.btn_theme_toggle.setText(icon_text)

    def _apply_styles(self) -> None:
        app = QApplication.instance()
        if app is None:
            return
        app.setStyleSheet(get_modern_stylesheet(self._theme))

    # UI 搭建
    def _build_ui(self) -> None:
        root_widget = QWidget()
        root_layout = QVBoxLayout(root_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        self.setCentralWidget(root_widget)

        # 1. Header Bar
        header = QFrame()
        header.setObjectName("HeaderBar")
        header.setFixedHeight(64)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 0, 24, 0)
        header_layout.setSpacing(16)

        # Logo / Title
        logo_label = QLabel("🧬") # Icon
        logo_label.setStyleSheet("font-size: 24px;")
        self.app_title_label = QLabel("Anti-Hallucination")
        self.app_title_label.setObjectName("AppTitle")
        
        header_layout.addWidget(logo_label)
        header_layout.addWidget(self.app_title_label)
        
        # Subtitle / Breadcrumb area
        self.current_project_label = QLabel("")
        self.current_project_label.setObjectName("MutedText")
        header_layout.addWidget(self.current_project_label)
        
        header_layout.addStretch()

        # User / Actions area
        self.btn_theme_toggle = QPushButton("🌙")
        self.btn_theme_toggle.setObjectName("GhostButton")
        self.btn_theme_toggle.setFixedSize(36, 36)
        self.btn_theme_toggle.setCursor(Qt.PointingHandCursor)
        self.btn_theme_toggle.clicked.connect(self._toggle_theme)
        self._update_theme_button_icon()
        header_layout.addWidget(self.btn_theme_toggle)

        btn_home = QPushButton("首页")
        btn_home.setObjectName("GhostButton")
        btn_home.setCursor(Qt.PointingHandCursor)
        btn_home.clicked.connect(self._show_dashboard)
        header_layout.addWidget(btn_home)

        root_layout.addWidget(header)

        # 2. Main Content Area (Stacked or Splitter)
        # We use a simple stacked approach logic: if _current_project is None -> Dashboard, else -> Project Page
        self.content_area = QWidget()
        self.content_layout = QVBoxLayout(self.content_area)
        self.content_layout.setContentsMargins(24, 24, 24, 24)
        root_layout.addWidget(self.content_area, 1)

        self.dashboard_page = self._build_dashboard_page()
        self.project_page = self._build_project_page()
        
        self.content_layout.addWidget(self.dashboard_page)
        self.content_layout.addWidget(self.project_page)
        
        # Default view
        self._show_dashboard()

    def _show_dashboard(self) -> None:
        self.dashboard_page.setVisible(True)
        self.project_page.setVisible(False)
        self.current_project_label.setText("")
        self._current_project = None
        self._load_projects()

    def _show_project_page(self) -> None:
        self.dashboard_page.setVisible(False)
        self.project_page.setVisible(True)

    def _build_dashboard_page(self) -> QWidget:
        page = QFrame()
        page.setObjectName("DashboardPage")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)

        # Dashboard Header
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
        
        self.dashboard_stat_chip = QLabel("0 Projects")
        self.dashboard_stat_chip.setObjectName("Chip")
        head.addWidget(self.dashboard_stat_chip)
        layout.addLayout(head)

        # Toolbar
        toolbar = QHBoxLayout()
        self.project_filter_edit = QLineEdit()
        self.project_filter_edit.setPlaceholderText("🔍 搜索项目...")
        self.project_filter_edit.setFixedWidth(300)
        self.project_filter_edit.textChanged.connect(self._apply_project_filter)
        
        btn_new_project = QPushButton("+ 新建项目")
        btn_new_project.setObjectName("PrimaryButton")
        btn_new_project.setCursor(Qt.PointingHandCursor)
        btn_new_project.clicked.connect(self._on_new_project_clicked)
        
        toolbar.addWidget(self.project_filter_edit)
        toolbar.addStretch()
        toolbar.addWidget(btn_new_project)
        layout.addLayout(toolbar)

        # Project Grid
        self.project_scroll = QScrollArea()
        self.project_scroll.setWidgetResizable(True)
        self.project_scroll.setFrameShape(QFrame.NoFrame)
        self.project_scroll.setStyleSheet("background: transparent;")
        
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        self.project_flow = FlowLayout(container, spacing=24)
        container.setLayout(self.project_flow)
        self.project_scroll.setWidget(container)
        
        layout.addWidget(self.project_scroll, 1)

        return page

    def _build_project_page(self) -> QWidget:
        page = QWidget()
        # No frame for page itself, using splitters
        layout = QHBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(24)

        # Left Panel: Version Tree
        left_panel = QFrame()
        left_panel.setObjectName("CardFrame")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(16, 16, 16, 16)
        left_layout.setSpacing(12)

        left_header = QHBoxLayout()
        left_title = QLabel("版本树")
        left_title.setObjectName("SectionTitle")
        left_header.addWidget(left_title)
        left_header.addStretch()
        
        # Actions for tree
        btn_root = QPushButton("根版本")
        btn_root.setObjectName("GhostButton")
        btn_root.setToolTip("创建新的根版本")
        btn_root.clicked.connect(self._on_new_root_version_clicked)
        
        btn_fork = QPushButton("分叉")
        btn_fork.setObjectName("GhostButton")
        btn_fork.setToolTip("基于当前版本创建子版本")
        btn_fork.clicked.connect(self._on_new_child_version_clicked)
        
        left_header.addWidget(btn_root)
        left_header.addWidget(btn_fork)
        left_layout.addLayout(left_header)

        self.version_tree = QTreeWidget()
        self.version_tree.setHeaderHidden(True)
        self.version_tree.setSelectionMode(QTreeWidget.ExtendedSelection)
        self.version_tree.itemSelectionChanged.connect(self._on_version_selected)
        self.version_tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.version_tree.customContextMenuRequested.connect(self._on_version_context_menu)
        self.version_tree.setIndentation(20)
        left_layout.addWidget(self.version_tree, 1)
        
        btn_compare = QPushButton("对比选中版本")
        btn_compare.setObjectName("SecondaryButton")
        btn_compare.clicked.connect(self._on_compare_versions_clicked)
        left_layout.addWidget(btn_compare)

        # Right Panel: Details & Resources
        right_scroll = QScrollArea()
        right_scroll.setWidgetResizable(True)
        right_scroll.setFrameShape(QFrame.NoFrame)
        right_scroll.setStyleSheet("background: transparent;")
        
        right_container = QWidget()
        right_container.setStyleSheet("background: transparent;")
        right_layout = QVBoxLayout(right_container)
        right_layout.setContentsMargins(0, 0, 8, 0) # Right padding for scrollbar
        right_layout.setSpacing(20)
        right_scroll.setWidget(right_container)

        # 1. Version Info Card
        info_card = QFrame()
        info_card.setObjectName("CardFrame")
        ic_layout = QVBoxLayout(info_card)
        ic_layout.setContentsMargins(20, 20, 20, 20)
        ic_layout.setSpacing(12)

        ic_header = QHBoxLayout()
        self.version_title_label = QLabel("未选择版本")
        self.version_title_label.setObjectName("PageTitle")
        ic_header.addWidget(self.version_title_label)
        ic_header.addStretch()
        
        self.btn_save_version_details = QPushButton("保存修改")
        self.btn_save_version_details.setObjectName("PrimaryButton")
        self.btn_save_version_details.clicked.connect(self._on_save_version_details_clicked)
        ic_header.addWidget(self.btn_save_version_details)
        ic_layout.addLayout(ic_header)
        
        self.version_time_label = QLabel("")
        self.version_time_label.setObjectName("MutedText")
        ic_layout.addWidget(self.version_time_label)

        # Form
        form_layout = QVBoxLayout()
        form_layout.setSpacing(8)
        
        form_layout.addWidget(QLabel("备注", objectName="SectionTitle"))
        self.version_notes_edit = QPlainTextEdit()
        self.version_notes_edit.setPlaceholderText("添加备注...")
        self.version_notes_edit.setMinimumHeight(80)
        form_layout.addWidget(self.version_notes_edit)
        
        form_layout.addWidget(QLabel("改动说明", objectName="SectionTitle"))
        self.change_edit = QPlainTextEdit()
        self.change_edit.setPlaceholderText("本次迭代的主要改动...")
        self.change_edit.setMinimumHeight(60)
        form_layout.addWidget(self.change_edit)
        
        meta_row = QHBoxLayout()
        meta_row.addWidget(QLabel("模块:"))
        self.module_edit = QLineEdit()
        self.module_edit.setPlaceholderText("首页 / 登录...")
        meta_row.addWidget(self.module_edit)
        
        meta_row.addWidget(QLabel("标签:"))
        self.tags_edit = QLineEdit()
        self.tags_edit.setPlaceholderText("TagA, TagB...")
        meta_row.addWidget(self.tags_edit)
        
        form_layout.addLayout(meta_row)
        ic_layout.addLayout(form_layout)
        
        right_layout.addWidget(info_card)

        # 2. Screenshots & Resources
        row_2 = QHBoxLayout()
        row_2.setSpacing(20)
        
        # Screenshots
        ss_card = QFrame()
        ss_card.setObjectName("CardFrame")
        ss_layout = QVBoxLayout(ss_card)
        ss_layout.setContentsMargins(16, 16, 16, 16)
        ss_head = QHBoxLayout()
        ss_head.addWidget(QLabel("截图", objectName="SectionTitle"))
        ss_head.addStretch()
        
        # IMPROVED: Add Screenshot Button
        btn_add_ss = QPushButton(" 上传截图")
        btn_add_ss.setObjectName("GhostButton")
        btn_add_ss.setIcon(QIcon()) # Can set icon later if needed, text is better now
        btn_add_ss.setCursor(Qt.PointingHandCursor)
        btn_add_ss.clicked.connect(self._on_add_screenshot_clicked)
        ss_head.addWidget(btn_add_ss)
        
        ss_layout.addLayout(ss_head)
        
        self.screenshot_list = QListWidget()
        self.screenshot_list.setViewMode(QListView.IconMode)
        self.screenshot_list.setFlow(QListView.LeftToRight)
        self.screenshot_list.setWrapping(False)
        self.screenshot_list.setIconSize(QSize(160, 100))
        self.screenshot_list.setSpacing(8)
        self.screenshot_list.setFixedHeight(140)
        self.screenshot_list.setStyleSheet("border: none;")
        self.screenshot_list.itemDoubleClicked.connect(self._on_screenshot_item_activated)
        ss_layout.addWidget(self.screenshot_list)
        
        row_2.addWidget(ss_card, 1) # Flex 1
        
        # Resources
        res_card = QFrame()
        res_card.setObjectName("CardFrame")
        res_layout = QVBoxLayout(res_card)
        res_layout.setContentsMargins(16, 16, 16, 16)
        
        res_head = QHBoxLayout()
        res_head.addWidget(QLabel("资源文件", objectName="SectionTitle"))
        res_head.addStretch()
        
        self.resource_mode_combo = QComboBox()
        self.resource_mode_combo.addItem("当前版本", userData="current")
        self.resource_mode_combo.addItem("整条分支", userData="branch")
        self.resource_mode_combo.currentIndexChanged.connect(self._on_resource_mode_changed)
        res_head.addWidget(self.resource_mode_combo)
        
        # IMPROVED: Add Resource Button
        btn_add_res = QPushButton(" 添加资源")
        btn_add_res.setObjectName("GhostButton")
        btn_add_res.setCursor(Qt.PointingHandCursor)
        # Menu for add resource
        self.btn_add_res = btn_add_res
        self.btn_add_res.clicked.connect(self._show_add_resource_menu)
        
        res_head.addWidget(btn_add_res)
        res_layout.addLayout(res_head)
        
        self.resource_list = QListWidget()
        self.resource_list.setStyleSheet("border: none;")
        self.resource_list.itemDoubleClicked.connect(self._on_resource_activated)
        res_layout.addWidget(self.resource_list)
        
        row_2.addWidget(res_card, 1) # Flex 1
        
        right_layout.addLayout(row_2)

        # 3. Timeline (Optional, maybe at bottom)
        timeline_card = QFrame()
        timeline_card.setObjectName("CardFrame")
        t_layout = QVBoxLayout(timeline_card)
        t_layout.setContentsMargins(16, 16, 16, 16)
        t_layout.addWidget(QLabel("分支演进", objectName="SectionTitle"))
        self.timeline_list = QListWidget()
        self.timeline_list.setStyleSheet("border: none;")
        self.timeline_list.setFixedHeight(100)
        t_layout.addWidget(self.timeline_list)
        right_layout.addWidget(timeline_card)

        # Add to splitter
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_scroll)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 7)
        splitter.setCollapsible(0, False)
        
        layout.addWidget(splitter)
        return page

    def _show_add_resource_menu(self) -> None:
        menu = QMenu(self)
        act_file = menu.addAction("📄 导入文件")
        act_url = menu.addAction("🔗 添加 URL")
        
        # Show menu at button position
        pos = self.btn_add_res.mapToGlobal(QPoint(0, self.btn_add_res.height()))
        action = menu.exec_(pos)
        
        if action == act_file:
            self._on_add_file_resource_clicked()
        elif action == act_url:
            self._on_add_url_resource_clicked()

    # 数据加载
    def _load_projects(self) -> None:
        projects = ProjectService.list_projects()
        filter_text = self.project_filter_edit.text().strip().lower()
        total_count = len(projects)
        filtered_count = 0

        self._clear_flow_widgets(self.project_flow)

        for proj in projects:
            if filter_text and filter_text not in proj.name.lower():
                continue
            filtered_count += 1
            versions_count = len(VersionService.list_versions(proj.id))
            card = ProjectCard(proj, versions_count=versions_count, on_open=self._select_project)
            self.project_flow.addWidget(card)
        self.dashboard_stat_chip.setText(f"{filtered_count} / {total_count} Projects")

    def _select_project(self, proj: Project) -> None:
        self._current_project = proj
        self.current_project_label.setText(f" / {proj.name}")
        self._show_project_page()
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
                    item.setExpanded(True) # Auto expand
                add_children(v.id, item)

        add_children(None, None)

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
                header_item = QListWidgetItem(f"🌿 {v.title}")
                header_item.setFlags(Qt.ItemIsEnabled)
                header_item.setTextAlignment(Qt.AlignCenter)
                # Note: Setting color directly here might conflict with theme changes if not careful, 
                # but let's stick to QSS handling most colors. 
                # Ideally use a custom delegate or widget, but simple item is okay.
                self.resource_list.addItem(header_item)
            resources = ResourceService.list_resources(v.id)
            for res in resources:
                if res.kind == "screenshot":
                    continue
                icon = "📄" if res.kind == "file" else "🔗"
                label = f"{icon}  {res.display_name}"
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
        if not item.data(Qt.UserRole): # Header item
            return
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
        return " ".join(parts)

    def _on_version_context_menu(self, pos: QPoint) -> None:
        item = self.version_tree.itemAt(pos)
        if item is None:
            return
        ver: Version = item.data(0, Qt.UserRole)
        menu = QMenu(self)
        act_delete = menu.addAction("🗑️ 删除该版本")
        action = menu.exec_(self.version_tree.mapToGlobal(pos))
        if action == act_delete:
            # 仅允许删除没有子节点的版本
            if item.childCount() > 0:
                QMessageBox.warning(
                    self,
                    "无法删除",
                    "该版本存在子版本，请先删除子版本。",
                )
                return
            from app.services.version_service import VersionService

            ok = VersionService.delete_version_if_leaf(ver.id)
            if not ok:
                QMessageBox.warning(
                    self,
                    "无法删除",
                    "删除失败，请重试。",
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
            self.version_notes_edit.setPlainText("")
            self.change_edit.setPlainText("")
            self.module_edit.setText("")
            self.tags_edit.setText("")
            self.timeline_list.clear()
            if hasattr(self, "screenshot_list"):
                self.screenshot_list.clear()
            return

        v = self._current_version
        self.version_title_label.setText(v.title)
        self.version_time_label.setText(v.created_at)

        self.version_notes_edit.setPlainText(v.notes or "")

        meta = _parse_metadata(v.metadata_json)
        self.change_edit.setPlainText(meta.get("change_summary", ""))
        self.module_edit.setText(meta.get("module", ""))
        tags = meta.get("tags") or []
        if isinstance(tags, list):
            self.tags_edit.setText(", ".join(tags))
        else:
            self.tags_edit.setText("")

        self._refresh_timeline(self._get_path_to_root(v))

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
