
def get_modern_stylesheet(theme: str = "light") -> str:
    """
    Returns a QSS stylesheet inspired by Tailwind CSS / Modern Web Design.
    Colors based on Tailwind Slate & Indigo palette.
    """
    
    # Palette Definition
    if theme == "dark":
        colors = {
            "bg_main": "#0f172a",       # Slate-900
            "bg_card": "#1e293b",       # Slate-800
            "bg_input": "#1e293b",      # Slate-800
            "bg_hover": "#334155",      # Slate-700
            "bg_selected": "#312e81",   # Indigo-900
            
            "text_primary": "#f8fafc",  # Slate-50
            "text_secondary": "#cbd5e1",# Slate-300
            "text_muted": "#94a3b8",    # Slate-400
            "text_inverse": "#ffffff",
            
            "border": "#334155",        # Slate-700
            "border_focus": "#6366f1",  # Indigo-500
            
            "primary": "#6366f1",       # Indigo-500
            "primary_hover": "#818cf8", # Indigo-400
            "primary_pressed": "#4f46e5",# Indigo-600
            
            "scroll_handle": "#475569", # Slate-600
            "scroll_hover": "#64748b",  # Slate-500
            
            "chip_bg": "#334155",       # Slate-700
            "chip_text": "#e2e8f0",     # Slate-200
            "chip_primary_bg": "#312e81", # Indigo-900
            "chip_primary_text": "#818cf8", # Indigo-400
        }
    else:
        # Light Theme
        colors = {
            "bg_main": "#f8fafc",       # Slate-50
            "bg_card": "#ffffff",       # White
            "bg_input": "#ffffff",      # White
            "bg_hover": "#f1f5f9",      # Slate-100
            "bg_selected": "#e0e7ff",   # Indigo-100
            
            "text_primary": "#1e293b",  # Slate-800
            "text_secondary": "#334155",# Slate-700
            "text_muted": "#64748b",    # Slate-500
            "text_inverse": "#ffffff",
            
            "border": "#e2e8f0",        # Slate-200
            "border_focus": "#6366f1",  # Indigo-500
            
            "primary": "#4f46e5",       # Indigo-600
            "primary_hover": "#4338ca", # Indigo-700
            "primary_pressed": "#3730a3",# Indigo-800
            
            "scroll_handle": "#cbd5e1", # Slate-300
            "scroll_hover": "#94a3b8",  # Slate-400
            
            "chip_bg": "#f1f5f9",       # Slate-100
            "chip_text": "#475569",     # Slate-600
            "chip_primary_bg": "#e0e7ff", # Indigo-100
            "chip_primary_text": "#4338ca", # Indigo-700
        }

    return f"""
    /* 全局设置 */
    QMainWindow, QDialog {{
        background-color: {colors["bg_main"]};
        color: {colors["text_secondary"]};
    }}

    QWidget {{
        font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
        font-size: 14px;
        color: {colors["text_secondary"]};
    }}

    /* 滚动条美化 */
    QScrollBar:vertical {{
        border: none;
        background: transparent;
        width: 8px;
        margin: 0px;
    }}
    QScrollBar::handle:vertical {{
        background: {colors["scroll_handle"]};
        min-height: 20px;
        border-radius: 4px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: {colors["scroll_hover"]};
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}

    QScrollBar:horizontal {{
        border: none;
        background: transparent;
        height: 8px;
        margin: 0px;
    }}
    QScrollBar::handle:horizontal {{
        background: {colors["scroll_handle"]};
        min-width: 20px;
        border-radius: 4px;
    }}
    QScrollBar::handle:horizontal:hover {{
        background: {colors["scroll_hover"]};
    }}
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}

    /* 顶部导航栏 / Header */
    #HeaderBar {{
        background-color: {colors["bg_card"]};
        border-bottom: 1px solid {colors["border"]};
    }}

    QLabel#AppTitle {{
        font-size: 24px;
        font-weight: 800;
        color: {colors["text_primary"]};
    }}

    QLabel#AppSubtitle {{
        font-size: 13px;
        color: {colors["text_muted"]};
        margin-top: 2px;
    }}

    /* 通用卡片容器 */
    QFrame#CardFrame, QFrame#ProjectPage, QFrame#DashboardPage {{
        background-color: {colors["bg_card"]};
        border: 1px solid {colors["border"]};
        border-radius: 16px;
    }}

    /* 标题文本 */
    QLabel#PageTitle {{
        font-size: 24px;
        font-weight: 700;
        color: {colors["text_primary"]};
    }}

    QLabel#SectionTitle {{
        font-size: 18px;
        font-weight: 600;
        color: {colors["text_secondary"]};
        margin-bottom: 8px;
    }}

    QLabel#PageSubtitle, QLabel#MutedText {{
        font-size: 13px;
        color: {colors["text_muted"]};
    }}

    /* 按钮样式 - Primary (Indigo) */
    QPushButton#PrimaryButton {{
        background-color: {colors["primary"]};
        color: {colors["text_inverse"]};
        border: none;
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 600;
        font-size: 14px;
    }}
    QPushButton#PrimaryButton:hover {{
        background-color: {colors["primary_hover"]};
    }}
    QPushButton#PrimaryButton:pressed {{
        background-color: {colors["primary_pressed"]};
    }}

    /* 按钮样式 - Secondary / Ghost */
    QPushButton#SecondaryButton, QPushButton#GhostButton {{
        background-color: {colors["bg_card"]};
        color: {colors["text_secondary"]};
        border: 1px solid {colors["border"]};
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 600;
    }}
    QPushButton#SecondaryButton:hover, QPushButton#GhostButton:hover {{
        background-color: {colors["bg_hover"]};
        color: {colors["text_primary"]};
        border-color: {colors["scroll_hover"]};
    }}

    /* 按钮样式 - Icon Button (无边框) */
    QPushButton#IconButton {{
        background-color: transparent;
        border: none;
        border-radius: 6px;
        padding: 4px;
    }}
    QPushButton#IconButton:hover {{
        background-color: {colors["bg_hover"]};
    }}

    /* 输入框 */
    QLineEdit, QPlainTextEdit, QComboBox {{
        background-color: {colors["bg_input"]};
        border: 1px solid {colors["border"]};
        border-radius: 8px;
        padding: 8px 12px;
        color: {colors["text_secondary"]};
        selection-background-color: {colors["bg_selected"]};
        selection-color: {colors["text_primary"]};
    }}
    QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus {{
        border: 2px solid {colors["border_focus"]};
        padding: 7px 11px; /* Adjust for border width change */
    }}
    QLineEdit::placeholder, QPlainTextEdit::placeholder {{
        color: {colors["text_muted"]};
    }}
    
    QComboBox QAbstractItemView {{
        background-color: {colors["bg_card"]};
        color: {colors["text_secondary"]};
        border: 1px solid {colors["border"]};
        selection-background-color: {colors["bg_selected"]};
        selection-color: {colors["text_primary"]};
    }}

    /* 列表与树 */
    QListWidget, QTreeWidget {{
        background-color: {colors["bg_card"]};
        border: 1px solid {colors["border"]};
        border-radius: 12px;
        outline: none;
        color: {colors["text_secondary"]};
    }}
    QListWidget::item, QTreeWidget::item {{
        padding: 8px;
        border-radius: 6px;
        margin: 2px 4px;
        color: {colors["text_secondary"]};
    }}
    QListWidget::item:selected, QTreeWidget::item:selected {{
        background-color: {colors["bg_selected"]};
        color: {colors["primary"]};
    }}
    QListWidget::item:hover, QTreeWidget::item:hover {{
        background-color: {colors["bg_hover"]};
    }}
    
    /* Project Card */
    QFrame#ProjectCard {{
        background-color: {colors["bg_card"]};
        border: 1px solid {colors["border"]};
        border-radius: 16px;
    }}
    QFrame#ProjectCard:hover {{
        border: 1px solid {colors["scroll_handle"]};
        background-color: {colors["bg_hover"]};
    }}
    
    QLabel#CardTitle {{
        font-size: 16px;
        font-weight: 700;
        color: {colors["text_primary"]};
    }}
    
    QLabel#CardDesc {{
        color: {colors["text_muted"]};
        font-size: 13px;
    }}

    /* Chips / Tags */
    QLabel#Chip {{
        background-color: {colors["chip_bg"]};
        color: {colors["chip_text"]};
        border-radius: 12px; /* Pill shape */
        padding: 4px 10px;
        font-size: 12px;
        font-weight: 600;
    }}
    QLabel#ChipPrimary {{
        background-color: {colors["chip_primary_bg"]};
        color: {colors["chip_primary_text"]};
        border-radius: 12px;
        padding: 4px 10px;
        font-size: 12px;
        font-weight: 700;
    }}

    /* Dialogs */
    QDialogButtonBox {{
        dialogbuttonbox-buttons-have-icons: 0;
    }}

    /* Splitter */
    QSplitter::handle {{
        background-color: {colors["border"]};
    }}
    """
