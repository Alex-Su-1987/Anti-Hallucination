from __future__ import annotations

from typing import Optional, Any
from pathlib import Path
import json

from PySide6.QtCore import Qt, QUrl, QPoint
from PySide6.QtGui import QDesktopServices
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
            background-color: #f3f7ff;
        }

        #HeaderBar {
            background-color: #ffffff;
            border-radius: 14px;
            border: 1px solid #e7ecff;
        }

        QFrame#CardFrame {
            background-color: #ffffff;
            border-radius: 14px;
            border: 1px solid #e7ecff;
        }

        QFrame#InnerCard {
            background-color: #f8fbff;
            border-radius: 12px;
            border: 1px solid #e7ecff;
        }

        QLabel {
            color: #1f2933;
            font-size: 13px;
        }

        QPushButton {
            background-color: #4f7cff;
            color: white;
            border-radius: 10px;
            padding: 8px 14px;
            border: none;
            font-weight: 600;
        }

        QPushButton:hover {
            background-color: #3f6cff;
        }

        QPushButton#ThemeToggleButton {
            background-color: #eef2ff;
            color: #334155;
            border: 1px solid #d9e2ff;
            font-weight: 600;
        }

        QPushButton#ThemeToggleButton:hover {
            background-color: #e6ecff;
        }

        QListWidget, QTreeWidget, QLineEdit, QPlainTextEdit, QComboBox {
            background-color: #f8fbff;
            border-radius: 10px;
            border: 1px solid #d9e2ff;
            padding: 6px;
        }

        QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus {
            border: 1px solid #4f7cff;
            background-color: #ffffff;
        }

        QTreeWidget::item:selected, QListWidget::item:selected {
            background-color: #dbeafe;
            color: #0f172a;
        }

        QHeaderView::section {
            background-color: #f1f5ff;
            color: #334155;
            border: none;
            padding: 6px 10px;
        }
    """


def _dark_stylesheet() -> str:
    return """
        QMainWindow {
            background-color: #0b1220;
        }

        #HeaderBar {
            background-color: #0f172a;
            border-radius: 14px;
            border: 1px solid #243047;
        }

        QFrame#CardFrame {
            background-color: #0f172a;
            border-radius: 14px;
            border: 1px solid #243047;
        }

        QFrame#InnerCard {
            background-color: #101c33;
            border-radius: 12px;
            border: 1px solid #243047;
        }

        QLabel {
            color: #e5e7eb;
            font-size: 13px;
        }

        QPushButton {
            background-color: #60a5fa;
            color: #0b1220;
            border-radius: 10px;
            padding: 8px 14px;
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
        }

        QPushButton#ThemeToggleButton:hover {
            background-color: #162443;
        }

        QListWidget, QTreeWidget, QLineEdit, QPlainTextEdit, QComboBox {
            background-color: #0b1324;
            border-radius: 10px;
            border: 1px solid #243047;
            padding: 6px;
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


class NewProjectDialog(QDialog):
    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setWindowTitle("新建项目")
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
        self.resize(1200, 700)

        self._current_project: Optional[Project] = None
        self._current_version: Optional[Version] = None
        self._versions_by_id: dict[int, Version] = {}
        self._resource_mode: str = "current"  # "current" or "branch"
        self._theme: str = self._load_theme()

        self._build_ui()
        self._apply_styles()
        self._load_projects()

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
        # 顶层容器 + Header + 主体区域
        root_widget = QWidget()
        root_layout = QVBoxLayout(root_widget)
        root_layout.setContentsMargins(16, 16, 16, 16)
        root_layout.setSpacing(12)
        self.setCentralWidget(root_widget)

        # Header 区域
        header = QWidget()
        header.setObjectName("HeaderBar")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(12, 8, 12, 8)

        self.app_title_label = QLabel("Anti-Hallucination")
        self.app_subtitle_label = QLabel("本地 AI 版本管理器")
        title_box = QVBoxLayout()
        title_box.addWidget(self.app_title_label)
        title_box.addWidget(self.app_subtitle_label)

        header_layout.addLayout(title_box)
        header_layout.addStretch()

        self.current_project_label = QLabel("当前项目：未选择")
        self.btn_theme_toggle = QPushButton("")
        self.btn_theme_toggle.setObjectName("ThemeToggleButton")
        self.btn_theme_toggle.clicked.connect(self._toggle_theme)
        header_layout.addWidget(self.btn_theme_toggle)
        header_layout.addWidget(self.current_project_label)

        root_layout.addWidget(header)

        # 主体区域：左右三列
        splitter = QSplitter(Qt.Horizontal)
        root_layout.addWidget(splitter)

        # 左侧：项目列表卡片
        left_card = QFrame()
        left_card.setObjectName("CardFrame")
        left_layout = QVBoxLayout(left_card)

        left_header = QHBoxLayout()
        left_title = QLabel("项目")
        self.project_filter_edit = QLineEdit()
        self.project_filter_edit.setPlaceholderText("过滤项目名称...")
        self.project_filter_edit.textChanged.connect(self._apply_project_filter)
        btn_new_project = QPushButton("新建项目")
        btn_new_project.clicked.connect(self._on_new_project_clicked)
        left_header.addWidget(left_title)
        left_header.addStretch()
        left_header.addWidget(self.project_filter_edit)
        left_header.addWidget(btn_new_project)

        self.project_list = QListWidget()
        self.project_list.itemSelectionChanged.connect(self._on_project_selected)

        left_layout.addLayout(left_header)
        left_layout.addWidget(self.project_list)

        # 中间：版本树卡片
        center_card = QFrame()
        center_card.setObjectName("CardFrame")
        center_layout = QVBoxLayout(center_card)

        center_title_row = QHBoxLayout()
        center_title = QLabel("版本树")
        btn_new_root_version = QPushButton("创建根版本")
        btn_new_root_version.clicked.connect(self._on_new_root_version_clicked)
        btn_new_child_version = QPushButton("从当前版本分叉")
        btn_new_child_version.clicked.connect(self._on_new_child_version_clicked)
        btn_compare_versions = QPushButton("对比选中两个版本")
        btn_compare_versions.clicked.connect(self._on_compare_versions_clicked)
        center_title_row.addWidget(center_title)
        center_title_row.addStretch()
        center_title_row.addWidget(btn_new_root_version)
        center_title_row.addWidget(btn_new_child_version)
        center_title_row.addWidget(btn_compare_versions)

        self.version_tree = QTreeWidget()
        self.version_tree.setHeaderLabels(["版本 / 时间"])
        self.version_tree.setSelectionMode(QTreeWidget.ExtendedSelection)
        self.version_tree.itemSelectionChanged.connect(self._on_version_selected)
        self.version_tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.version_tree.customContextMenuRequested.connect(
            self._on_version_context_menu
        )

        center_layout.addLayout(center_title_row)
        center_layout.addWidget(self.version_tree)

        # 右侧：版本详情 + 时间线 + 资源卡片
        right_card = QFrame()
        right_card.setObjectName("CardFrame")
        right_layout = QVBoxLayout(right_card)
        right_layout.setSpacing(12)

        # 版本概要与备注
        version_frame = QFrame()
        version_frame.setObjectName("InnerCard")
        v_layout = QVBoxLayout(version_frame)

        v_title_row = QHBoxLayout()
        v_title_label = QLabel("版本详情")
        self.btn_save_version_details = QPushButton("保存版本信息")
        self.btn_save_version_details.clicked.connect(
            self._on_save_version_details_clicked
        )
        v_title_row.addWidget(v_title_label)
        v_title_row.addStretch()
        v_title_row.addWidget(self.btn_save_version_details)

        self.version_title_label = QLabel("未选择版本")
        self.version_time_label = QLabel("")
        self.version_path_label = QLabel("")
        self.version_notes_edit = QPlainTextEdit()
        self.version_notes_edit.setPlaceholderText("在这里记录该版本的总体备注（可选）")
        self.version_notes_edit.setMinimumHeight(120)

        v_layout.addLayout(v_title_row)
        v_layout.addWidget(self.version_title_label)
        v_layout.addWidget(self.version_time_label)
        v_layout.addWidget(self.version_path_label)
        v_layout.addWidget(QLabel("备注"))
        v_layout.addWidget(self.version_notes_edit)

        # 改动说明与标签
        change_frame = QFrame()
        change_frame.setObjectName("InnerCard")
        c_layout = QVBoxLayout(change_frame)
        c_layout.addWidget(QLabel("改动说明"))
        self.change_edit = QPlainTextEdit()
        self.change_edit.setPlaceholderText("这次版本主要改了什么？（可选）")
        self.change_edit.setMinimumHeight(110)
        c_layout.addWidget(self.change_edit)

        module_row = QHBoxLayout()
        module_label = QLabel("主要模块")
        self.module_edit = QLineEdit()
        self.module_edit.setPlaceholderText("例如：首页 / 登录页 / 详情页（可选）")
        module_row.addWidget(module_label)
        module_row.addWidget(self.module_edit)
        c_layout.addLayout(module_row)

        tags_row = QHBoxLayout()
        tags_label = QLabel("标签")
        self.tags_edit = QLineEdit()
        self.tags_edit.setPlaceholderText("标签，逗号分隔，例如：布局A, 深色")
        tags_row.addWidget(tags_label)
        tags_row.addWidget(self.tags_edit)
        c_layout.addLayout(tags_row)

        # 分支时间线
        timeline_frame = QFrame()
        timeline_frame.setObjectName("InnerCard")
        t_layout = QVBoxLayout(timeline_frame)
        t_layout.addWidget(QLabel("分支时间线"))
        self.timeline_list = QListWidget()
        t_layout.addWidget(self.timeline_list)

        # 资源列表与模式切换
        resources_frame = QFrame()
        resources_frame.setObjectName("InnerCard")
        r_layout = QVBoxLayout(resources_frame)

        r_header = QHBoxLayout()
        r_title = QLabel("资源")
        self.resource_mode_combo = QComboBox()
        self.resource_mode_combo.addItem("仅当前版本", userData="current")
        self.resource_mode_combo.addItem("整条分支", userData="branch")
        self.resource_mode_combo.currentIndexChanged.connect(
            self._on_resource_mode_changed
        )
        r_header.addWidget(r_title)
        r_header.addStretch()
        r_header.addWidget(self.resource_mode_combo)

        btn_row = QHBoxLayout()
        btn_add_file = QPushButton("导入文件资源")
        btn_add_file.clicked.connect(self._on_add_file_resource_clicked)
        btn_add_url = QPushButton("添加 URL 资源")
        btn_add_url.clicked.connect(self._on_add_url_resource_clicked)
        btn_row.addWidget(btn_add_file)
        btn_row.addWidget(btn_add_url)

        self.resource_list = QListWidget()
        self.resource_list.itemDoubleClicked.connect(self._on_resource_activated)

        r_layout.addLayout(r_header)
        r_layout.addLayout(btn_row)
        r_layout.addWidget(self.resource_list)

        right_layout.addWidget(version_frame)
        right_layout.addWidget(change_frame)
        right_layout.addWidget(timeline_frame)
        right_layout.addWidget(resources_frame)

        splitter.addWidget(left_card)
        splitter.addWidget(center_card)
        splitter.addWidget(right_card)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        splitter.setStretchFactor(2, 3)

    # 数据加载
    def _load_projects(self) -> None:
        self.project_list.clear()
        projects = ProjectService.list_projects()
        filter_text = self.project_filter_edit.text().strip().lower()
        for proj in projects:
            if filter_text and filter_text not in proj.name.lower():
                continue
            item = QListWidgetItem(proj.name)
            item.setData(Qt.UserRole, proj)
            self.project_list.addItem(item)

    def _load_versions_for_current_project(self) -> None:
        self.version_tree.clear()
        self._current_version = None
        self.resource_list.clear()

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
                label = f"[{res.kind}] {res.display_name}"
                item = QListWidgetItem(label)
                item.setData(Qt.UserRole, res)
                self.resource_list.addItem(item)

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

    def _on_project_selected(self) -> None:
        items = self.project_list.selectedItems()
        if not items:
            self._current_project = None
            self.version_tree.clear()
            self.resource_list.clear()
            self.current_project_label.setText("当前项目：未选择")
            return
        proj: Project = items[0].data(Qt.UserRole)
        self._current_project = proj
        self.current_project_label.setText(f"当前项目：{proj.name}")
        self._load_versions_for_current_project()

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
            return
        # 使用最后选中的项作为“当前版本”
        ver: Version = items[-1].data(0, Qt.UserRole)
        self._current_version = ver
        self._refresh_version_details_panel()
        self._load_resources_for_current_version()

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
        if res.kind == "file":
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

