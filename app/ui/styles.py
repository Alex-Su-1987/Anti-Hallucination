
def get_modern_stylesheet() -> str:
    """
    Returns a QSS stylesheet inspired by Tailwind CSS / Modern Web Design.
    Colors based on Tailwind Slate & Indigo palette.
    """
    return """
    /* 全局设置 */
    QMainWindow, QDialog {
        background-color: #f8fafc; /* Slate-50 */
        color: #334155; /* Slate-700 */
    }

    QWidget {
        font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
        font-size: 14px;
        color: #334155;
    }

    /* 滚动条美化 */
    QScrollBar:vertical {
        border: none;
        background: transparent;
        width: 8px;
        margin: 0px;
    }
    QScrollBar::handle:vertical {
        background: #cbd5e1; /* Slate-300 */
        min-height: 20px;
        border-radius: 4px;
    }
    QScrollBar::handle:vertical:hover {
        background: #94a3b8; /* Slate-400 */
    }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0px;
    }

    QScrollBar:horizontal {
        border: none;
        background: transparent;
        height: 8px;
        margin: 0px;
    }
    QScrollBar::handle:horizontal {
        background: #cbd5e1;
        min-width: 20px;
        border-radius: 4px;
    }
    QScrollBar::handle:horizontal:hover {
        background: #94a3b8;
    }
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
        width: 0px;
    }

    /* 顶部导航栏 / Header */
    #HeaderBar {
        background-color: #ffffff;
        border-bottom: 1px solid #e2e8f0; /* Slate-200 */
    }

    QLabel#AppTitle {
        font-size: 24px;
        font-weight: 800;
        color: #0f172a; /* Slate-900 */
    }

    QLabel#AppSubtitle {
        font-size: 13px;
        color: #64748b; /* Slate-500 */
        margin-top: 2px;
    }

    /* 通用卡片容器 */
    QFrame#CardFrame, QFrame#ProjectPage, QFrame#DashboardPage {
        background-color: #ffffff;
        border: 1px solid #e2e8f0; /* Slate-200 */
        border-radius: 16px;
    }

    /* 标题文本 */
    QLabel#PageTitle {
        font-size: 24px;
        font-weight: 700;
        color: #1e293b; /* Slate-800 */
    }

    QLabel#SectionTitle {
        font-size: 18px;
        font-weight: 600;
        color: #334155; /* Slate-700 */
        margin-bottom: 8px;
    }

    QLabel#PageSubtitle, QLabel#MutedText {
        font-size: 13px;
        color: #64748b; /* Slate-500 */
    }

    /* 按钮样式 - Primary (Indigo) */
    QPushButton#PrimaryButton {
        background-color: #4f46e5; /* Indigo-600 */
        color: #ffffff;
        border: none;
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 600;
        font-size: 14px;
    }
    QPushButton#PrimaryButton:hover {
        background-color: #4338ca; /* Indigo-700 */
    }
    QPushButton#PrimaryButton:pressed {
        background-color: #3730a3; /* Indigo-800 */
    }

    /* 按钮样式 - Secondary / Ghost */
    QPushButton#SecondaryButton, QPushButton#GhostButton {
        background-color: #ffffff;
        color: #475569; /* Slate-600 */
        border: 1px solid #cbd5e1; /* Slate-300 */
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 600;
    }
    QPushButton#SecondaryButton:hover, QPushButton#GhostButton:hover {
        background-color: #f1f5f9; /* Slate-100 */
        color: #1e293b; /* Slate-800 */
        border-color: #94a3b8; /* Slate-400 */
    }

    /* 按钮样式 - Icon Button (无边框) */
    QPushButton#IconButton {
        background-color: transparent;
        border: none;
        border-radius: 6px;
        padding: 4px;
    }
    QPushButton#IconButton:hover {
        background-color: #f1f5f9; /* Slate-100 */
    }

    /* 输入框 */
    QLineEdit, QPlainTextEdit, QComboBox {
        background-color: #ffffff;
        border: 1px solid #cbd5e1; /* Slate-300 */
        border-radius: 8px;
        padding: 8px 12px;
        color: #334155; /* Slate-700 */
        selection-background-color: #e0e7ff; /* Indigo-100 */
        selection-color: #1e293b;
    }
    QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus {
        border: 2px solid #6366f1; /* Indigo-500 */
        padding: 7px 11px; /* Adjust for border width change */
    }
    QLineEdit::placeholder, QPlainTextEdit::placeholder {
        color: #94a3b8; /* Slate-400 */
    }

    /* 列表与树 */
    QListWidget, QTreeWidget {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        outline: none;
    }
    QListWidget::item, QTreeWidget::item {
        padding: 8px;
        border-radius: 6px;
        margin: 2px 4px;
    }
    QListWidget::item:selected, QTreeWidget::item:selected {
        background-color: #e0e7ff; /* Indigo-100 */
        color: #3730a3; /* Indigo-800 */
    }
    QListWidget::item:hover, QTreeWidget::item:hover {
        background-color: #f1f5f9; /* Slate-100 */
    }

    /* Project Card */
    QFrame#ProjectCard {
        background-color: #ffffff;
        border: 1px solid #e2e8f0; /* Slate-200 */
        border-radius: 16px;
    }
    QFrame#ProjectCard:hover {
        border: 1px solid #cbd5e1; /* Slate-300 */
        background-color: #fcfcfc;
    }
    
    QLabel#CardTitle {
        font-size: 16px;
        font-weight: 700;
        color: #1e293b;
    }
    
    QLabel#CardDesc {
        color: #64748b;
        font-size: 13px;
    }

    /* Chips / Tags */
    QLabel#Chip {
        background-color: #f1f5f9; /* Slate-100 */
        color: #475569; /* Slate-600 */
        border-radius: 12px; /* Pill shape */
        padding: 4px 10px;
        font-size: 12px;
        font-weight: 600;
    }
    QLabel#ChipPrimary {
        background-color: #e0e7ff; /* Indigo-100 */
        color: #4338ca; /* Indigo-700 */
        border-radius: 12px;
        padding: 4px 10px;
        font-size: 12px;
        font-weight: 700;
    }

    /* Dialogs */
    QDialogButtonBox {
        dialogbuttonbox-buttons-have-icons: 0;
    }

    /* Splitter */
    QSplitter::handle {
        background-color: #e2e8f0;
    }
    """
