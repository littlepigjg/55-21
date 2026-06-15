import copy
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QFormLayout, QLineEdit, QPushButton, QLabel, QGroupBox, QTabWidget,
    QWidget, QSpinBox, QCheckBox, QFileDialog, QMessageBox, QColorDialog,
    QFrame, QScrollArea, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QColor, QIcon, QPixmap, QPainter

from ..theme import ThemeManager, ThemedMessageBox
from ..theme.widgets import IconHelper


class ColorPreviewButton(QPushButton):
    color_changed = pyqtSignal(str)

    def __init__(self, color: str = "#000000", parent=None):
        super().__init__(parent)
        self._color = color
        self.setFixedSize(40, 24)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clicked.connect(self._pick_color)
        self._update_display()

    def _update_display(self):
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self._color};
                border: 1px solid #888;
                border-radius: 4px;
            }}
            QPushButton:hover {{
                border: 2px solid #4a9eff;
            }}
        """)
        self.setToolTip(self._color)

    def _pick_color(self):
        color = QColorDialog.getColor(QColor(self._color), self, "选择颜色")
        if color.isValid():
            self._color = color.name()
            self._update_display()
            self.color_changed.emit(self._color)

    def set_color(self, color: str):
        self._color = color
        self._update_display()

    def get_color(self) -> str:
        return self._color


class ThemePreviewWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setMinimumHeight(200)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        title = QLabel("主题预览")
        title.setProperty("class", "title")
        layout.addWidget(title)

        desc = QLabel("此区域实时显示当前主题配置的效果")
        desc.setProperty("class", "subtitle")
        layout.addWidget(desc)

        form_group = QGroupBox("表单控件")
        form_layout = QFormLayout(form_group)
        form_layout.addRow("文本输入:", QLineEdit("示例文字"))
        combo = QLineEdit("下拉选择")
        form_layout.addRow("选择框:", combo)
        check = QCheckBox("复选框选项")
        check.setChecked(True)
        form_layout.addRow("", check)
        layout.addWidget(form_group)

        btn_row = QHBoxLayout()
        btn_primary = QPushButton("主要按钮")
        btn_primary.setProperty("class", "primary")
        btn_row.addWidget(btn_primary)
        btn_normal = QPushButton("普通按钮")
        btn_row.addWidget(btn_normal)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        layout.addStretch()


class ThemeSettingsDialog(QDialog):
    theme_applied = pyqtSignal(str)

    COLOR_CATEGORIES = [
        ("基础颜色", ["background", "surface", "surface_alt"]),
        ("文字颜色", ["text", "text_secondary", "text_disabled"]),
        ("强调色", ["accent", "accent_hover", "accent_pressed", "accent_text"]),
        ("边框与分割", ["border", "border_alt"]),
        ("状态颜色", ["success", "warning", "error", "info"]),
        ("交互状态", ["selection", "hover"]),
        ("菜单栏", ["menubar_bg", "menubar_text"]),
        ("状态栏", ["statusbar_bg", "statusbar_text"]),
        ("滚动条", ["scrollbar_bg", "scrollbar_handle", "scrollbar_handle_hover"]),
        ("标签页", ["tab_bg", "tab_selected", "tab_text", "tab_text_selected"]),
        ("表头", ["header_bg", "header_border"]),
        ("工具提示", ["tooltip_bg", "tooltip_text", "tooltip_border"]),
    ]

    COLOR_LABELS = {
        "background": "窗口背景",
        "surface": "面板背景",
        "surface_alt": "次要面板",
        "text": "主要文字",
        "text_secondary": "次要文字",
        "text_disabled": "禁用文字",
        "accent": "强调色",
        "accent_hover": "强调色(悬停)",
        "accent_pressed": "强调色(按下)",
        "accent_text": "强调色上文字",
        "border": "边框",
        "border_alt": "次要边框",
        "success": "成功",
        "warning": "警告",
        "error": "错误",
        "info": "信息",
        "selection": "选中背景",
        "hover": "悬停背景",
        "menubar_bg": "菜单栏背景",
        "menubar_text": "菜单栏文字",
        "statusbar_bg": "状态栏背景",
        "statusbar_text": "状态栏文字",
        "scrollbar_bg": "滚动条背景",
        "scrollbar_handle": "滚动条滑块",
        "scrollbar_handle_hover": "滚动条滑块(悬停)",
        "tab_bg": "标签页(未选中)",
        "tab_selected": "标签页(选中)",
        "tab_text": "标签文字(未选中)",
        "tab_text_selected": "标签文字(选中)",
        "header_bg": "表头背景",
        "header_border": "表头边框",
        "tooltip_bg": "提示背景",
        "tooltip_text": "提示文字",
        "tooltip_border": "提示边框",
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self._mgr = ThemeManager.instance()
        self._temp_theme = self._mgr.get_current_theme()
        self._preview_active = False
        self.setWindowTitle("主题设置")
        self.setMinimumSize(900, 600)
        self._init_ui()
        self._refresh_theme_list()
        self._load_theme_to_editor(self._temp_theme)

    def _init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)

        left_panel = QVBoxLayout()
        left_panel.setSpacing(8)

        list_label = QLabel("主题列表")
        list_label.setProperty("class", "title")
        left_panel.addWidget(list_label)

        self.theme_list = QListWidget()
        self.theme_list.currentItemChanged.connect(self._on_theme_selected)
        left_panel.addWidget(self.theme_list, 1)

        list_btn_row = QHBoxLayout()
        self.new_theme_btn = QPushButton("➕ 新建")
        self.new_theme_btn.clicked.connect(self._new_custom_theme)
        list_btn_row.addWidget(self.new_theme_btn)

        self.duplicate_btn = QPushButton("📋 复制")
        self.duplicate_btn.clicked.connect(self._duplicate_theme)
        list_btn_row.addWidget(self.duplicate_btn)

        self.delete_btn = QPushButton("🗑️ 删除")
        self.delete_btn.clicked.connect(self._delete_theme)
        list_btn_row.addWidget(self.delete_btn)
        left_panel.addLayout(list_btn_row)

        main_layout.addLayout(left_panel, 1)

        right_panel = QVBoxLayout()
        right_panel.setSpacing(8)

        self.tabs = QTabWidget()
        self._build_info_tab()
        self._build_colors_tab()
        self._build_fonts_tab()
        self._build_spacing_tab()
        self._build_preview_tab()
        right_panel.addWidget(self.tabs, 1)

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        self.reset_btn = QPushButton("重置预览")
        self.reset_btn.clicked.connect(self._reset_preview)
        btn_row.addWidget(self.reset_btn)

        self.apply_btn = QPushButton("应用")
        self.apply_btn.setProperty("class", "primary")
        self.apply_btn.clicked.connect(self._apply_theme)
        btn_row.addWidget(self.apply_btn)

        self.ok_btn = QPushButton("确定")
        self.ok_btn.clicked.connect(self._on_ok)
        btn_row.addWidget(self.ok_btn)

        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)

        right_panel.addLayout(btn_row)
        main_layout.addLayout(right_panel, 3)

    def _build_info_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        self.theme_name_edit = QLineEdit()
        self.theme_name_edit.textChanged.connect(self._on_info_changed)
        layout.addRow("主题名称:", self.theme_name_edit)

        self.theme_desc_edit = QLineEdit()
        self.theme_desc_edit.textChanged.connect(self._on_info_changed)
        layout.addRow("描述:", self.theme_desc_edit)

        self.theme_author_edit = QLineEdit()
        self.theme_author_edit.textChanged.connect(self._on_info_changed)
        layout.addRow("作者:", self.theme_author_edit)

        self.theme_version_edit = QLineEdit()
        self.theme_version_edit.setText("1.0")
        self.theme_version_edit.textChanged.connect(self._on_info_changed)
        layout.addRow("版本:", self.theme_version_edit)

        self.builtin_label = QLabel()
        layout.addRow("类型:", self.builtin_label)

        tab.setLayout(layout)
        self.tabs.addTab(tab, "基本信息")

    def _build_colors_tab(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        self.color_buttons = {}

        for category, keys in self.COLOR_CATEGORIES:
            group = QGroupBox(category)
            form = QFormLayout(group)
            form.setSpacing(6)
            for key in keys:
                btn = ColorPreviewButton("#000000")
                btn.color_changed.connect(lambda c, k=key: self._on_color_changed(k, c))
                self.color_buttons[key] = btn
                label_text = self.COLOR_LABELS.get(key, key)
                form.addRow(f"{label_text}:", btn)
            layout.addWidget(group)

        layout.addStretch()
        scroll.setWidget(container)
        self.tabs.addTab(scroll, "颜色")

    def _build_fonts_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        self.font_family_edit = QLineEdit()
        self.font_family_edit.textChanged.connect(self._on_font_changed)
        layout.addRow("字体族:", self.font_family_edit)

        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(6, 24)
        self.font_size_spin.valueChanged.connect(self._on_font_changed)
        layout.addRow("字号(pt):", self.font_size_spin)

        self.title_size_spin = QSpinBox()
        self.title_size_spin.setRange(8, 32)
        self.title_size_spin.valueChanged.connect(self._on_font_changed)
        layout.addRow("标题字号(pt):", self.title_size_spin)

        self.title_bold_cb = QCheckBox("标题加粗")
        self.title_bold_cb.toggled.connect(self._on_font_changed)
        layout.addRow("", self.title_bold_cb)

        self.mono_font_edit = QLineEdit()
        self.mono_font_edit.textChanged.connect(self._on_font_changed)
        layout.addRow("等宽字体:", self.mono_font_edit)

        tab.setLayout(layout)
        self.tabs.addTab(tab, "字体")

    def _build_spacing_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        self.spacing_spins = {}
        spacing_items = [
            ("padding", "内边距"),
            ("padding_small", "小内边距"),
            ("padding_large", "大内边距"),
            ("margin", "外边距"),
            ("margin_small", "小外边距"),
            ("margin_large", "大外边距"),
            ("spacing", "间距"),
            ("border_radius", "圆角半径"),
            ("border_radius_large", "大圆角半径"),
            ("border_width", "边框宽度"),
        ]

        for key, label in spacing_items:
            spin = QSpinBox()
            spin.setRange(0, 64)
            spin.valueChanged.connect(lambda v, k=key: self._on_spacing_changed(k, v))
            self.spacing_spins[key] = spin
            layout.addRow(f"{label}(px):", spin)

        tab.setLayout(layout)
        self.tabs.addTab(tab, "间距与圆角")

    def _build_preview_tab(self):
        self.preview_widget = ThemePreviewWidget()
        self.tabs.addTab(self.preview_widget, "实时预览")

    def _refresh_theme_list(self):
        self.theme_list.blockSignals(True)
        self.theme_list.clear()
        current_id = self._mgr.get_current_theme_id()

        themes = self._mgr.get_all_themes()
        for tid, theme in sorted(themes.items()):
            item = QListWidgetItem()
            is_builtin = theme.get("is_builtin", False)
            icon_text = "🌙" if tid == "dark" else ("☀️" if tid == "light" else "🎨")
            prefix = "[内置] " if is_builtin else "[自定义] "
            item.setText(f"{icon_text} {prefix}{theme.get('name', tid)}")
            item.setData(Qt.ItemDataRole.UserRole, tid)

            if is_builtin:
                f = item.font()
                f.setBold(True)
                item.setFont(f)

            self.theme_list.addItem(item)

            if tid == current_id:
                self.theme_list.setCurrentItem(item)

        self.theme_list.blockSignals(False)

    def _on_theme_selected(self, current: QListWidgetItem, previous: QListWidgetItem):
        if current is None:
            return
        tid = current.data(Qt.ItemDataRole.UserRole)
        theme = self._mgr.get_theme(tid)
        if theme:
            self._temp_theme = copy.deepcopy(theme)
            self._temp_theme_id = tid
            self._load_theme_to_editor(self._temp_theme)
            self._apply_temp_preview()

    def _load_theme_to_editor(self, theme: dict):
        colors = theme.get("colors", {})
        fonts = theme.get("fonts", {})
        spacing = theme.get("spacing", {})

        self.theme_name_edit.setText(theme.get("name", ""))
        self.theme_desc_edit.setText(theme.get("description", ""))
        self.theme_author_edit.setText(theme.get("author", ""))
        self.theme_version_edit.setText(theme.get("version", "1.0"))

        is_builtin = theme.get("is_builtin", False)
        self.builtin_label.setText("内置主题（不可编辑名称）" if is_builtin else "自定义主题")
        self.theme_name_edit.setEnabled(not is_builtin)

        for key, btn in self.color_buttons.items():
            btn.set_color(colors.get(key, "#000000"))

        self.font_family_edit.setText(fonts.get("family", ""))
        self.font_size_spin.setValue(fonts.get("size", 9))
        self.title_size_spin.setValue(fonts.get("title_size", 13))
        self.title_bold_cb.setChecked(fonts.get("title_bold", True))
        self.mono_font_edit.setText(fonts.get("monospace_family", ""))

        for key, spin in self.spacing_spins.items():
            spin.setValue(spacing.get(key, 4))

    def _on_info_changed(self):
        if self._temp_theme.get("is_builtin", False):
            return
        self._temp_theme["name"] = self.theme_name_edit.text()
        self._temp_theme["description"] = self.theme_desc_edit.text()
        self._temp_theme["author"] = self.theme_author_edit.text()
        self._temp_theme["version"] = self.theme_version_edit.text()
        self._apply_temp_preview()

    def _on_color_changed(self, key: str, color: str):
        self._temp_theme.setdefault("colors", {})[key] = color
        self._apply_temp_preview()

    def _on_font_changed(self):
        fonts = self._temp_theme.setdefault("fonts", {})
        fonts["family"] = self.font_family_edit.text()
        fonts["size"] = self.font_size_spin.value()
        fonts["title_size"] = self.title_size_spin.value()
        fonts["title_bold"] = self.title_bold_cb.isChecked()
        fonts["monospace_family"] = self.mono_font_edit.text()
        self._apply_temp_preview()

    def _on_spacing_changed(self, key: str, value: int):
        self._temp_theme.setdefault("spacing", {})[key] = value
        self._apply_temp_preview()

    def _apply_temp_preview(self):
        from PyQt6.QtWidgets import QApplication
        from ..theme.style_builder import StyleSheetBuilder
        builder = StyleSheetBuilder()
        stylesheet = builder.build(self._temp_theme)
        self._preview_active = True

        app = QApplication.instance()
        if app:
            app.setStyleSheet(stylesheet)

    def _reset_preview(self):
        self._mgr.apply_theme(self._mgr.get_current_theme_id(), animate=False)
        self._preview_active = False

    def _new_custom_theme(self):
        base = self._mgr.get_theme("light")
        base["name"] = "我的主题"
        base["description"] = "自定义主题"
        base["author"] = "User"
        base["version"] = "1.0"
        base["is_builtin"] = False

        self._temp_theme = copy.deepcopy(base)
        self._temp_theme_id = None
        self._load_theme_to_editor(self._temp_theme)
        self._apply_temp_preview()

    def _duplicate_theme(self):
        current = self.theme_list.currentItem()
        if not current:
            return
        tid = current.data(Qt.ItemDataRole.UserRole)
        theme = self._mgr.get_theme(tid)
        if not theme:
            return

        theme["name"] = f"{theme.get('name', tid)} 副本"
        theme["description"] = theme.get("description", "") + " (副本)"
        theme["is_builtin"] = False

        self._temp_theme = copy.deepcopy(theme)
        self._temp_theme_id = None
        self._load_theme_to_editor(self._temp_theme)
        self._apply_temp_preview()

    def _delete_theme(self):
        current = self.theme_list.currentItem()
        if not current:
            return
        tid = current.data(Qt.ItemDataRole.UserRole)
        if self._mgr.is_builtin(tid):
            ThemedMessageBox.warning(self, "提示", "内置主题不可删除")
            return

        reply = ThemedMessageBox.question(
            self, "确认删除",
            f"确定要删除主题「{self._mgr.get_theme(tid).get('name', tid)}」吗？"
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        self._mgr.delete_custom_theme(tid)
        self._refresh_theme_list()

    def _apply_theme(self):
        if self._temp_theme.get("is_builtin", False):
            for i in range(self.theme_list.count()):
                item = self.theme_list.item(i)
                tid = item.data(Qt.ItemDataRole.UserRole)
                theme = self._mgr.get_theme(tid)
                if theme and theme.get("is_builtin", False) and \
                   theme.get("name") == self._temp_theme.get("name"):
                    self._mgr.apply_theme(tid, animate=True)
                    self.theme_applied.emit(tid)
                    return
            return

        name = self.theme_name_edit.text().strip()
        if not name:
            ThemedMessageBox.warning(self, "提示", "请输入主题名称")
            return

        theme_id = self._temp_theme_id or f"custom_{len(self._mgr.get_all_themes())}"

        if self._mgr.is_builtin(theme_id):
            theme_id = f"custom_{name}"

        self._mgr.save_custom_theme(theme_id, self._temp_theme)
        self._mgr.apply_theme(theme_id, animate=True)
        self.theme_applied.emit(theme_id)
        self._temp_theme_id = theme_id
        self._refresh_theme_list()

    def _on_ok(self):
        self._apply_theme()
        self.accept()

    def closeEvent(self, event):
        if self._preview_active:
            self._reset_preview()
        super().closeEvent(event)
