class StyleSheetBuilder:
    def build(self, theme: dict) -> str:
        c = theme.get("colors", {})
        f = theme.get("fonts", {})
        s = theme.get("spacing", {})

        font_family = f.get("family", "Microsoft YaHei UI")
        font_size = f.get("size", 9)
        title_size = f.get("title_size", 13)
        title_bold = f.get("title_bold", True)

        pad = s.get("padding", 8)
        pad_sm = s.get("padding_small", 4)
        pad_lg = s.get("padding_large", 16)
        margin = s.get("margin", 8)
        radius = s.get("border_radius", 4)
        radius_lg = s.get("border_radius_large", 6)
        bw = s.get("border_width", 1)
        spacing = s.get("spacing", 6)

        parts = []

        parts.append(f"""
* {{
    font-family: "{font_family}";
    font-size: {font_size}pt;
}}
""")

        parts.append(f"""
QWidget {{
    background-color: {c.get("background", "#f5f6fa")};
    color: {c.get("text", "#1e1e1e")};
}}
""")

        parts.append(f"""
QMainWindow {{
    background-color: {c.get("background", "#f5f6fa")};
}}
""")

        parts.append(f"""
QMenuBar {{
    background-color: {c.get("menubar_bg", "#ffffff")};
    color: {c.get("menubar_text", "#1e1e1e")};
    border-bottom: {bw}px solid {c.get("border", "#dddddd")};
    padding: {pad_sm}px 0;
}}
QMenuBar::item {{
    background: transparent;
    padding: {pad_sm}px {pad}px;
    border-radius: {radius}px;
}}
QMenuBar::item:selected {{
    background-color: {c.get("hover", "#f0f7ff")};
}}
QMenuBar::item:pressed {{
    background-color: {c.get("accent", "#4a9eff")};
    color: {c.get("accent_text", "#ffffff")};
}}
""")

        parts.append(f"""
QMenu {{
    background-color: {c.get("surface", "#ffffff")};
    color: {c.get("text", "#1e1e1e")};
    border: {bw}px solid {c.get("border", "#dddddd")};
    border-radius: {radius}px;
    padding: {pad_sm}px 0;
}}
QMenu::item {{
    padding: {pad_sm}px {pad_lg}px;
    border-radius: {radius}px;
    margin: 1px {pad_sm}px;
}}
QMenu::item:selected {{
    background-color: {c.get("accent", "#4a9eff")};
    color: {c.get("accent_text", "#ffffff")};
}}
QMenu::separator {{
    height: 1px;
    background-color: {c.get("border_alt", "#eeeeee")};
    margin: {pad_sm}px {pad}px;
}}
""")

        parts.append(f"""
QStatusBar {{
    background-color: {c.get("statusbar_bg", "#f0f0f0")};
    color: {c.get("statusbar_text", "#333333")};
    border-top: {bw}px solid {c.get("border", "#dddddd")};
}}
QStatusBar QLabel {{
    background: transparent;
    color: {c.get("statusbar_text", "#333333")};
}}
""")

        parts.append(f"""
QGroupBox {{
    font-weight: bold;
    border: {bw}px solid {c.get("border", "#dddddd")};
    border-radius: {radius_lg}px;
    margin-top: {margin}px;
    padding-top: {pad}px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: {pad}px;
    padding: 0 {pad_sm}px;
    background-color: {c.get("background", "#f5f6fa")};
    color: {c.get("text", "#1e1e1e")};
}}
""")

        parts.append(f"""
QPushButton {{
    background-color: {c.get("surface", "#ffffff")};
    color: {c.get("text", "#1e1e1e")};
    border: {bw}px solid {c.get("border", "#dddddd")};
    border-radius: {radius}px;
    padding: {pad_sm}px {pad}px;
}}
QPushButton:hover {{
    background-color: {c.get("hover", "#f0f7ff")};
    border-color: {c.get("accent", "#4a9eff")};
}}
QPushButton:pressed {{
    background-color: {c.get("accent", "#4a9eff")};
    color: {c.get("accent_text", "#ffffff")};
    border-color: {c.get("accent_pressed", "#2e78cc")};
}}
QPushButton:disabled {{
    background-color: {c.get("surface_alt", "#fafafa")};
    color: {c.get("text_disabled", "#999999")};
    border-color: {c.get("border_alt", "#eeeeee")};
}}
""")

        parts.append(f"""
QPushButton[class="primary"] {{
    background-color: {c.get("accent", "#4a9eff")};
    color: {c.get("accent_text", "#ffffff")};
    border: none;
    font-weight: bold;
}}
QPushButton[class="primary"]:hover {{
    background-color: {c.get("accent_hover", "#3d8be0")};
}}
QPushButton[class="primary"]:pressed {{
    background-color: {c.get("accent_pressed", "#2e78cc")};
}}
QPushButton[class="primary"]:disabled {{
    background-color: {c.get("text_disabled", "#999999")};
    color: {c.get("surface", "#ffffff")};
}}
""")

        parts.append(f"""
QPushButton[class="danger"] {{
    background-color: {c.get("error", "#ff4d4f")};
    color: {c.get("accent_text", "#ffffff")};
    border: none;
}}
QPushButton[class="danger"]:hover {{
    background-color: {c.get("error", "#ff4d4f")};
    opacity: 0.85;
}}
""")

        parts.append(f"""
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox {{
    background-color: {c.get("surface", "#ffffff")};
    color: {c.get("text", "#1e1e1e")};
    border: {bw}px solid {c.get("border", "#dddddd")};
    border-radius: {radius}px;
    padding: {pad_sm}px {pad}px;
    selection-background-color: {c.get("selection", "#4a9eff33")};
    selection-color: {c.get("text", "#1e1e1e")};
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus,
QSpinBox:focus, QDoubleSpinBox:focus {{
    border-color: {c.get("accent", "#4a9eff")};
}}
QLineEdit:disabled, QTextEdit:disabled, QPlainTextEdit:disabled,
QSpinBox:disabled, QDoubleSpinBox:disabled {{
    background-color: {c.get("surface_alt", "#fafafa")};
    color: {c.get("text_disabled", "#999999")};
}}
""")

        parts.append(f"""
QComboBox {{
    background-color: {c.get("surface", "#ffffff")};
    color: {c.get("text", "#1e1e1e")};
    border: {bw}px solid {c.get("border", "#dddddd")};
    border-radius: {radius}px;
    padding: {pad_sm}px {pad}px;
}}
QComboBox:hover {{
    border-color: {c.get("accent", "#4a9eff")};
}}
QComboBox:disabled {{
    background-color: {c.get("surface_alt", "#fafafa")};
    color: {c.get("text_disabled", "#999999")};
}}
QComboBox::drop-down {{
    border: none;
    width: 20px;
}}
QComboBox::down-arrow {{
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid {c.get("text_secondary", "#555555")};
    margin-right: {pad}px;
}}
QComboBox QAbstractItemView {{
    background-color: {c.get("surface", "#ffffff")};
    color: {c.get("text", "#1e1e1e")};
    border: {bw}px solid {c.get("border", "#dddddd")};
    border-radius: {radius}px;
    selection-background-color: {c.get("accent", "#4a9eff")};
    selection-color: {c.get("accent_text", "#ffffff")};
    padding: {pad_sm}px 0;
    outline: none;
}}
""")

        parts.append(f"""
QTableWidget, QTableView, QListView, QTreeView, QListWidget {{
    background-color: {c.get("surface", "#ffffff")};
    color: {c.get("text", "#1e1e1e")};
    border: {bw}px solid {c.get("border", "#dddddd")};
    border-radius: {radius}px;
    gridline-color: {c.get("border_alt", "#eeeeee")};
    selection-background-color: {c.get("selection", "#4a9eff33")};
    selection-color: {c.get("text", "#1e1e1e")};
    outline: none;
}}
QTableWidget::item:hover, QTableView::item:hover,
QListView::item:hover, QTreeView::item:hover, QListWidget::item:hover {{
    background-color: {c.get("hover", "#f0f7ff")};
}}
QTableWidget::item:selected, QTableView::item:selected,
QListView::item:selected, QTreeView::item:selected, QListWidget::item:selected {{
    background-color: {c.get("selection", "#4a9eff33")};
    color: {c.get("text", "#1e1e1e")};
}}
""")

        parts.append(f"""
QHeaderView::section {{
    background-color: {c.get("header_bg", "#fafafa")};
    color: {c.get("text", "#1e1e1e")};
    border: none;
    border-bottom: 2px solid {c.get("header_border", "#dddddd")};
    padding: {pad_sm}px {pad}px;
    font-weight: bold;
}}
""")

        parts.append(f"""
QTabWidget::pane {{
    border: {bw}px solid {c.get("border", "#dddddd")};
    border-radius: {radius}px;
    background-color: {c.get("surface", "#ffffff")};
    top: -1px;
}}
QTabBar::tab {{
    background-color: {c.get("tab_bg", "#e8e8e8")};
    color: {c.get("tab_text", "#555555")};
    padding: {pad_sm}px {pad_lg}px;
    border-top-left-radius: {radius}px;
    border-top-right-radius: {radius}px;
    border: {bw}px solid transparent;
    border-bottom: none;
    margin-right: 2px;
}}
QTabBar::tab:selected {{
    background-color: {c.get("tab_selected", "#ffffff")};
    color: {c.get("tab_text_selected", "#1e1e1e")};
    border-color: {c.get("border", "#dddddd")};
}}
QTabBar::tab:hover:!selected {{
    background-color: {c.get("hover", "#f0f7ff")};
}}
""")

        parts.append(f"""
QProgressBar {{
    background-color: {c.get("surface_alt", "#fafafa")};
    border: {bw}px solid {c.get("border", "#dddddd")};
    border-radius: {radius}px;
    text-align: center;
    color: {c.get("text", "#1e1e1e")};
    height: 16px;
}}
QProgressBar::chunk {{
    background-color: {c.get("accent", "#4a9eff")};
    border-radius: {radius - 1}px;
}}
""")

        parts.append(f"""
QCheckBox, QRadioButton {{
    spacing: {spacing}px;
    color: {c.get("text", "#1e1e1e")};
}}
QCheckBox::indicator, QRadioButton::indicator {{
    width: 16px;
    height: 16px;
    border-radius: {radius}px;
    border: {bw}px solid {c.get("border", "#dddddd")};
    background-color: {c.get("surface", "#ffffff")};
}}
QCheckBox::indicator:hover, QRadioButton::indicator:hover {{
    border-color: {c.get("accent", "#4a9eff")};
}}
QCheckBox::indicator:checked {{
    background-color: {c.get("accent", "#4a9eff")};
    border-color: {c.get("accent", "#4a9eff")};
    image: none;
}}
QRadioButton::indicator {{
    border-radius: 8px;
}}
QRadioButton::indicator:checked {{
    background-color: {c.get("surface", "#ffffff")};
    border: 4px solid {c.get("accent", "#4a9eff")};
}}
QCheckBox:disabled, QRadioButton:disabled {{
    color: {c.get("text_disabled", "#999999")};
}}
QCheckBox::indicator:disabled, QRadioButton::indicator:disabled {{
    background-color: {c.get("surface_alt", "#fafafa")};
    border-color: {c.get("border_alt", "#eeeeee")};
}}
""")

        parts.append(f"""
QScrollBar:vertical {{
    background-color: {c.get("scrollbar_bg", "#f0f0f0")};
    width: 10px;
    border-radius: 5px;
    margin: 0;
}}
QScrollBar::handle:vertical {{
    background-color: {c.get("scrollbar_handle", "#c0c0c0")};
    border-radius: 5px;
    min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{
    background-color: {c.get("scrollbar_handle_hover", "#a0a0a0")};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: none;
}}

QScrollBar:horizontal {{
    background-color: {c.get("scrollbar_bg", "#f0f0f0")};
    height: 10px;
    border-radius: 5px;
    margin: 0;
}}
QScrollBar::handle:horizontal {{
    background-color: {c.get("scrollbar_handle", "#c0c0c0")};
    border-radius: 5px;
    min-width: 30px;
}}
QScrollBar::handle:horizontal:hover {{
    background-color: {c.get("scrollbar_handle_hover", "#a0a0a0")};
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0px;
}}
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
    background: none;
}}
""")

        parts.append(f"""
QToolTip {{
    background-color: {c.get("tooltip_bg", "#ffffff")};
    color: {c.get("tooltip_text", "#1e1e1e")};
    border: {bw}px solid {c.get("tooltip_border", "#cccccc")};
    border-radius: {radius}px;
    padding: {pad_sm}px {pad}px;
}}
""")

        parts.append(f"""
QDialog {{
    background-color: {c.get("background", "#f5f6fa")};
}}
""")

        parts.append(f"""
QFileDialog, QFontDialog, QColorDialog {{
    background-color: {c.get("background", "#f5f6fa")};
    color: {c.get("text", "#1e1e1e")};
}}
""")

        parts.append(f"""
QLabel[class="title"] {{
    font-size: {title_size}pt;
    font-weight: {'bold' if title_bold else 'normal'};
    color: {c.get("text", "#1e1e1e")};
}}
QLabel[class="subtitle"] {{
    color: {c.get("text_secondary", "#555555")};
}}
QLabel[class="hint"] {{
    color: {c.get("text_disabled", "#999999")};
}}
QLabel[class="error"] {{
    color: {c.get("error", "#ff4d4f")};
}}
QLabel[class="success"] {{
    color: {c.get("success", "#52c41a")};
}}
QLabel[class="warning"] {{
    color: {c.get("warning", "#faad14")};
}}
""")

        parts.append(f"""
QSplitter::handle {{
    background-color: {c.get("border_alt", "#eeeeee")};
}}
QSplitter::handle:horizontal {{
    width: 2px;
}}
QSplitter::handle:vertical {{
    height: 2px;
}}
QSplitter::handle:hover {{
    background-color: {c.get("accent", "#4a9eff")};
}}
""")

        parts.append(f"""
QFrame[class="card"] {{
    background-color: {c.get("surface", "#ffffff")};
    border: {bw}px solid {c.get("border", "#dddddd")};
    border-radius: {radius_lg}px;
}}
""")

        return "\n".join(parts)
