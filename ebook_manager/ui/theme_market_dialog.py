import json
from pathlib import Path
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QComboBox, QListWidget, QListWidgetItem, QFrame, QGridLayout,
    QProgressBar, QMessageBox, QScrollArea, QWidget, QTextEdit
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QColor, QIcon, QPixmap, QPainter, QLinearGradient, QBrush

from ..theme import ThemeManager, ThemedMessageBox


class ThemeMarketCard(QFrame):
    download_requested = pyqtSignal(dict)
    preview_requested = pyqtSignal(dict)

    def __init__(self, theme_data: dict, parent=None):
        super().__init__(parent)
        self._theme_data = theme_data
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setMinimumHeight(180)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        colors = self._theme_data.get("colors", {})
        preview = self._create_color_preview(colors)
        layout.addWidget(preview, 2)

        name_row = QHBoxLayout()
        name_label = QLabel(self._theme_data.get("name", "未知主题"))
        f = name_label.font()
        f.setBold(True)
        f.setPointSize(f.pointSize() + 1)
        name_label.setFont(f)
        name_row.addWidget(name_label)
        name_row.addStretch()

        author = self._theme_data.get("author", "未知作者")
        version = self._theme_data.get("version", "1.0")
        author_label = QLabel(f"v{version} · {author}")
        author_label.setProperty("class", "subtitle")
        name_row.addWidget(author_label)
        layout.addLayout(name_row)

        desc = self._theme_data.get("description", "")
        desc_label = QLabel(desc if desc else "暂无描述")
        desc_label.setWordWrap(True)
        desc_label.setProperty("class", "subtitle")
        layout.addWidget(desc_label, 1)

        stats_row = QHBoxLayout()
        downloads = self._theme_data.get("downloads", 0)
        likes = self._theme_data.get("likes", 0)
        stats_row.addWidget(QLabel(f"⬇️ {downloads}"))
        stats_row.addWidget(QLabel(f"❤️ {likes}"))
        stats_row.addStretch()

        self.preview_btn = QPushButton("预览")
        self.preview_btn.clicked.connect(lambda: self.preview_requested.emit(self._theme_data))
        stats_row.addWidget(self.preview_btn)

        self.download_btn = QPushButton("下载")
        self.download_btn.setProperty("class", "primary")
        self.download_btn.clicked.connect(lambda: self.download_requested.emit(self._theme_data))
        stats_row.addWidget(self.download_btn)
        layout.addLayout(stats_row)

    def _create_color_preview(self, colors: dict) -> QFrame:
        preview = QFrame()
        preview.setMinimumHeight(50)

        bg = colors.get("background", "#ffffff")
        accent = colors.get("accent", "#4a9eff")
        text = colors.get("text", "#000000")
        surface = colors.get("surface", "#ffffff")

        preview.setStyleSheet(f"""
            QFrame {{
                background-color: {bg};
                border: 1px solid {colors.get('border', '#ddd')};
                border-radius: 4px;
            }}
        """)

        inner = QHBoxLayout(preview)
        inner.setContentsMargins(8, 8, 8, 8)
        inner.setSpacing(4)

        color_samples = [bg, accent, surface, text]
        for c in color_samples[:4]:
            swatch = QFrame()
            swatch.setFixedWidth(30)
            swatch.setStyleSheet(f"""
                QFrame {{
                    background-color: {c};
                    border-radius: 3px;
                }}
            """)
            inner.addWidget(swatch)

        inner.addStretch()
        return preview

    def set_downloaded(self, downloaded: bool):
        if downloaded:
            self.download_btn.setText("已下载")
            self.download_btn.setEnabled(False)

    def mouseDoubleClickEvent(self, event):
        self.preview_requested.emit(self._theme_data)
        super().mouseDoubleClickEvent(event)


class MarketFetchThread(QThread):
    finished_signal = pyqtSignal(list)
    error_signal = pyqtSignal(str)

    def __init__(self, category: str = "all", keyword: str = ""):
        super().__init__()
        self._category = category
        self._keyword = keyword

    def run(self):
        try:
            sample_themes = self._get_sample_market_themes()
            filtered = self._filter(sample_themes)
            self.finished_signal.emit(filtered)
        except Exception as e:
            self.error_signal.emit(str(e))

    def _get_sample_market_themes(self) -> list:
        return [
            {
                "id": "market_obsidian",
                "name": "Obsidian 暗夜",
                "description": "深邃的黑曜石风格，适合夜间阅读",
                "author": "ThemeMaster",
                "version": "1.2",
                "downloads": 12580,
                "likes": 892,
                "category": "dark",
                "is_builtin": False,
                "colors": {
                    "background": "#0a0a0a",
                    "surface": "#121212",
                    "surface_alt": "#1a1a1a",
                    "border": "#333333",
                    "border_alt": "#2a2a2a",
                    "text": "#e0e0e0",
                    "text_secondary": "#888888",
                    "text_disabled": "#555555",
                    "accent": "#7c3aed",
                    "accent_hover": "#8b5cf6",
                    "accent_pressed": "#6d28d9",
                    "accent_text": "#ffffff",
                    "success": "#10b981",
                    "warning": "#f59e0b",
                    "error": "#ef4444",
                    "info": "#3b82f6",
                    "selection": "#7c3aed40",
                    "hover": "#1a1a2e",
                    "menubar_bg": "#0a0a0a",
                    "menubar_text": "#e0e0e0",
                    "statusbar_bg": "#121212",
                    "statusbar_text": "#e0e0e0",
                    "scrollbar_bg": "#0a0a0a",
                    "scrollbar_handle": "#333333",
                    "scrollbar_handle_hover": "#444444",
                    "tab_bg": "#1a1a1a",
                    "tab_selected": "#0a0a0a",
                    "tab_text": "#888888",
                    "tab_text_selected": "#ffffff",
                    "header_bg": "#1a1a1a",
                    "header_border": "#333333",
                    "tooltip_bg": "#121212",
                    "tooltip_text": "#e0e0e0",
                    "tooltip_border": "#333333",
                },
                "fonts": {
                    "family": "Microsoft YaHei UI",
                    "size": 9,
                    "title_size": 13,
                    "title_bold": True,
                    "monospace_family": "Consolas",
                },
                "spacing": {
                    "padding": 8,
                    "padding_small": 4,
                    "padding_large": 16,
                    "margin": 8,
                    "margin_small": 4,
                    "margin_large": 16,
                    "spacing": 6,
                    "border_radius": 6,
                    "border_radius_large": 10,
                    "border_width": 1,
                },
            },
            {
                "id": "market_sakura",
                "name": "樱花浅粉",
                "description": "温柔的粉色系主题，温暖治愈",
                "author": "SakuraDesign",
                "version": "1.0",
                "downloads": 8742,
                "likes": 651,
                "category": "light",
                "is_builtin": False,
                "colors": {
                    "background": "#fff5f7",
                    "surface": "#ffffff",
                    "surface_alt": "#fff0f3",
                    "border": "#f8c8d0",
                    "border_alt": "#fde2e7",
                    "text": "#4a3340",
                    "text_secondary": "#886677",
                    "text_disabled": "#ccb0b8",
                    "accent": "#ec4899",
                    "accent_hover": "#f472b6",
                    "accent_pressed": "#db2777",
                    "accent_text": "#ffffff",
                    "success": "#10b981",
                    "warning": "#f59e0b",
                    "error": "#ef4444",
                    "info": "#8b5cf6",
                    "selection": "#ec489933",
                    "hover": "#fff0f5",
                    "menubar_bg": "#ffffff",
                    "menubar_text": "#4a3340",
                    "statusbar_bg": "#fff0f3",
                    "statusbar_text": "#4a3340",
                    "scrollbar_bg": "#fff5f7",
                    "scrollbar_handle": "#f8c8d0",
                    "scrollbar_handle_hover": "#f0a0b0",
                    "tab_bg": "#fde2e7",
                    "tab_selected": "#ffffff",
                    "tab_text": "#886677",
                    "tab_text_selected": "#4a3340",
                    "header_bg": "#fff0f3",
                    "header_border": "#f8c8d0",
                    "tooltip_bg": "#ffffff",
                    "tooltip_text": "#4a3340",
                    "tooltip_border": "#f8c8d0",
                },
                "fonts": {
                    "family": "Microsoft YaHei UI",
                    "size": 9,
                    "title_size": 13,
                    "title_bold": True,
                    "monospace_family": "Consolas",
                },
                "spacing": {
                    "padding": 8,
                    "padding_small": 4,
                    "padding_large": 16,
                    "margin": 8,
                    "margin_small": 4,
                    "margin_large": 16,
                    "spacing": 6,
                    "border_radius": 8,
                    "border_radius_large": 12,
                    "border_width": 1,
                },
            },
            {
                "id": "market_ocean",
                "name": "深海蓝调",
                "description": "宁静的海洋蓝色调，沉稳大气",
                "author": "OceanBlue",
                "version": "2.0",
                "downloads": 15230,
                "likes": 1087,
                "category": "dark",
                "is_builtin": False,
                "colors": {
                    "background": "#0f172a",
                    "surface": "#1e293b",
                    "surface_alt": "#334155",
                    "border": "#475569",
                    "border_alt": "#334155",
                    "text": "#e2e8f0",
                    "text_secondary": "#94a3b8",
                    "text_disabled": "#64748b",
                    "accent": "#0ea5e9",
                    "accent_hover": "#38bdf8",
                    "accent_pressed": "#0284c7",
                    "accent_text": "#ffffff",
                    "success": "#22c55e",
                    "warning": "#eab308",
                    "error": "#ef4444",
                    "info": "#0ea5e9",
                    "selection": "#0ea5e940",
                    "hover": "#1e3a5f",
                    "menubar_bg": "#0f172a",
                    "menubar_text": "#e2e8f0",
                    "statusbar_bg": "#1e293b",
                    "statusbar_text": "#e2e8f0",
                    "scrollbar_bg": "#0f172a",
                    "scrollbar_handle": "#475569",
                    "scrollbar_handle_hover": "#64748b",
                    "tab_bg": "#334155",
                    "tab_selected": "#0f172a",
                    "tab_text": "#94a3b8",
                    "tab_text_selected": "#ffffff",
                    "header_bg": "#1e293b",
                    "header_border": "#475569",
                    "tooltip_bg": "#1e293b",
                    "tooltip_text": "#e2e8f0",
                    "tooltip_border": "#475569",
                },
                "fonts": {
                    "family": "Microsoft YaHei UI",
                    "size": 9,
                    "title_size": 13,
                    "title_bold": True,
                    "monospace_family": "Consolas",
                },
                "spacing": {
                    "padding": 8,
                    "padding_small": 4,
                    "padding_large": 16,
                    "margin": 8,
                    "margin_small": 4,
                    "margin_large": 16,
                    "spacing": 6,
                    "border_radius": 4,
                    "border_radius_large": 6,
                    "border_width": 1,
                },
            },
            {
                "id": "market_forest",
                "name": "森林绿意",
                "description": "清新自然的绿色主题，护眼舒适",
                "author": "GreenLife",
                "version": "1.1",
                "downloads": 6890,
                "likes": 523,
                "category": "light",
                "is_builtin": False,
                "colors": {
                    "background": "#f0fdf4",
                    "surface": "#ffffff",
                    "surface_alt": "#dcfce7",
                    "border": "#bbf7d0",
                    "border_alt": "#dcfce7",
                    "text": "#14532d",
                    "text_secondary": "#166534",
                    "text_disabled": "#86efac",
                    "accent": "#22c55e",
                    "accent_hover": "#4ade80",
                    "accent_pressed": "#16a34a",
                    "accent_text": "#ffffff",
                    "success": "#16a34a",
                    "warning": "#f59e0b",
                    "error": "#ef4444",
                    "info": "#0ea5e9",
                    "selection": "#22c55e33",
                    "hover": "#dcfce7",
                    "menubar_bg": "#ffffff",
                    "menubar_text": "#14532d",
                    "statusbar_bg": "#dcfce7",
                    "statusbar_text": "#14532d",
                    "scrollbar_bg": "#f0fdf4",
                    "scrollbar_handle": "#bbf7d0",
                    "scrollbar_handle_hover": "#86efac",
                    "tab_bg": "#dcfce7",
                    "tab_selected": "#ffffff",
                    "tab_text": "#166534",
                    "tab_text_selected": "#14532d",
                    "header_bg": "#dcfce7",
                    "header_border": "#bbf7d0",
                    "tooltip_bg": "#ffffff",
                    "tooltip_text": "#14532d",
                    "tooltip_border": "#bbf7d0",
                },
                "fonts": {
                    "family": "Microsoft YaHei UI",
                    "size": 9,
                    "title_size": 13,
                    "title_bold": True,
                    "monospace_family": "Consolas",
                },
                "spacing": {
                    "padding": 8,
                    "padding_small": 4,
                    "padding_large": 16,
                    "margin": 8,
                    "margin_small": 4,
                    "margin_large": 16,
                    "spacing": 6,
                    "border_radius": 6,
                    "border_radius_large": 10,
                    "border_width": 1,
                },
            },
            {
                "id": "market_sunset",
                "name": "黄昏暖阳",
                "description": "温暖的橙黄色调，温馨舒适",
                "author": "SunsetArt",
                "version": "1.0",
                "downloads": 4521,
                "likes": 387,
                "category": "light",
                "is_builtin": False,
                "colors": {
                    "background": "#fff7ed",
                    "surface": "#ffffff",
                    "surface_alt": "#ffedd5",
                    "border": "#fed7aa",
                    "border_alt": "#ffedd5",
                    "text": "#7c2d12",
                    "text_secondary": "#9a3412",
                    "text_disabled": "#fdba74",
                    "accent": "#f97316",
                    "accent_hover": "#fb923c",
                    "accent_pressed": "#ea580c",
                    "accent_text": "#ffffff",
                    "success": "#22c55e",
                    "warning": "#f59e0b",
                    "error": "#ef4444",
                    "info": "#0ea5e9",
                    "selection": "#f9731633",
                    "hover": "#ffedd5",
                    "menubar_bg": "#ffffff",
                    "menubar_text": "#7c2d12",
                    "statusbar_bg": "#ffedd5",
                    "statusbar_text": "#7c2d12",
                    "scrollbar_bg": "#fff7ed",
                    "scrollbar_handle": "#fed7aa",
                    "scrollbar_handle_hover": "#fdba74",
                    "tab_bg": "#ffedd5",
                    "tab_selected": "#ffffff",
                    "tab_text": "#9a3412",
                    "tab_text_selected": "#7c2d12",
                    "header_bg": "#ffedd5",
                    "header_border": "#fed7aa",
                    "tooltip_bg": "#ffffff",
                    "tooltip_text": "#7c2d12",
                    "tooltip_border": "#fed7aa",
                },
                "fonts": {
                    "family": "Microsoft YaHei UI",
                    "size": 9,
                    "title_size": 13,
                    "title_bold": True,
                    "monospace_family": "Consolas",
                },
                "spacing": {
                    "padding": 8,
                    "padding_small": 4,
                    "padding_large": 16,
                    "margin": 8,
                    "margin_small": 4,
                    "margin_large": 16,
                    "spacing": 6,
                    "border_radius": 8,
                    "border_radius_large": 12,
                    "border_width": 1,
                },
            },
            {
                "id": "market_nord",
                "name": "Nord 极夜",
                "description": "基于 Nord 配色的冷色调深色主题",
                "author": "ArcticTheme",
                "version": "1.3",
                "downloads": 19870,
                "likes": 1456,
                "category": "dark",
                "is_builtin": False,
                "colors": {
                    "background": "#2e3440",
                    "surface": "#3b4252",
                    "surface_alt": "#434c5e",
                    "border": "#4c566a",
                    "border_alt": "#434c5e",
                    "text": "#eceff4",
                    "text_secondary": "#d8dee9",
                    "text_disabled": "#6b7280",
                    "accent": "#88c0d0",
                    "accent_hover": "#a3d4e0",
                    "accent_pressed": "#73a9b8",
                    "accent_text": "#2e3440",
                    "success": "#a3be8c",
                    "warning": "#ebcb8b",
                    "error": "#bf616a",
                    "info": "#81a1c1",
                    "selection": "#88c0d040",
                    "hover": "#434c5e",
                    "menubar_bg": "#2e3440",
                    "menubar_text": "#eceff4",
                    "statusbar_bg": "#3b4252",
                    "statusbar_text": "#eceff4",
                    "scrollbar_bg": "#2e3440",
                    "scrollbar_handle": "#4c566a",
                    "scrollbar_handle_hover": "#5e6a80",
                    "tab_bg": "#434c5e",
                    "tab_selected": "#2e3440",
                    "tab_text": "#d8dee9",
                    "tab_text_selected": "#eceff4",
                    "header_bg": "#434c5e",
                    "header_border": "#4c566a",
                    "tooltip_bg": "#3b4252",
                    "tooltip_text": "#eceff4",
                    "tooltip_border": "#4c566a",
                },
                "fonts": {
                    "family": "Microsoft YaHei UI",
                    "size": 9,
                    "title_size": 13,
                    "title_bold": True,
                    "monospace_family": "Consolas",
                },
                "spacing": {
                    "padding": 8,
                    "padding_small": 4,
                    "padding_large": 16,
                    "margin": 8,
                    "margin_small": 4,
                    "margin_large": 16,
                    "spacing": 6,
                    "border_radius": 4,
                    "border_radius_large": 6,
                    "border_width": 1,
                },
            },
        ]

    def _filter(self, themes: list) -> list:
        result = themes
        if self._category and self._category != "all":
            result = [t for t in result if t.get("category") == self._category]
        if self._keyword:
            kw = self._keyword.lower()
            result = [t for t in result
                      if kw in t.get("name", "").lower()
                      or kw in t.get("author", "").lower()
                      or kw in t.get("description", "").lower()]
        return result


class ThemeMarketDialog(QDialog):
    theme_downloaded = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._mgr = ThemeManager.instance()
        self._market_themes: list = []
        self._downloaded_ids = set(self._mgr.get_all_themes().keys())
        self.setWindowTitle("主题市场")
        self.setMinimumSize(900, 650)
        self._init_ui()
        self._load_market_themes()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        header = QLabel("🎨 主题市场")
        header.setProperty("class", "title")
        layout.addWidget(header)

        intro = QLabel("发现并下载社区分享的精美主题，或上传您的自定义主题与他人分享")
        intro.setProperty("class", "subtitle")
        intro.setWordWrap(True)
        layout.addWidget(intro)

        search_row = QHBoxLayout()

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("搜索主题名称、作者或描述...")
        self.search_edit.returnPressed.connect(self._load_market_themes)
        search_row.addWidget(self.search_edit, 1)

        self.category_combo = QComboBox()
        self.category_combo.addItem("全部主题", "all")
        self.category_combo.addItem("深色主题", "dark")
        self.category_combo.addItem("浅色主题", "light")
        self.category_combo.currentIndexChanged.connect(self._load_market_themes)
        search_row.addWidget(self.category_combo)

        search_btn = QPushButton("🔍 搜索")
        search_btn.clicked.connect(self._load_market_themes)
        search_row.addWidget(search_btn)

        layout.addLayout(search_row)

        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setRange(0, 0)
        layout.addWidget(self.progress)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.cards_container = QWidget()
        self.cards_layout = QGridLayout(self.cards_container)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout.setSpacing(12)

        scroll.setWidget(self.cards_container)
        layout.addWidget(scroll, 1)

        hint = QLabel("💡 提示：双击主题卡片可预览效果")
        hint.setProperty("class", "hint")
        layout.addWidget(hint)

        btn_row = QHBoxLayout()
        self.upload_btn = QPushButton("📤 上传我的主题")
        self.upload_btn.clicked.connect(self._upload_theme)
        btn_row.addWidget(self.upload_btn)
        btn_row.addStretch()

        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.clicked.connect(self._load_market_themes)
        btn_row.addWidget(refresh_btn)

        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)

        layout.addLayout(btn_row)

    def _load_market_themes(self):
        keyword = self.search_edit.text().strip()
        category = self.category_combo.currentData()

        self.progress.setVisible(True)
        self._clear_cards()

        self._fetch_thread = MarketFetchThread(category, keyword)
        self._fetch_thread.finished_signal.connect(self._on_market_loaded)
        self._fetch_thread.error_signal.connect(self._on_market_error)
        self._fetch_thread.start()

    def _clear_cards(self):
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _on_market_loaded(self, themes: list):
        self.progress.setVisible(False)
        self._market_themes = themes

        if not themes:
            empty = QLabel("未找到匹配的主题")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setProperty("class", "hint")
            self.cards_layout.addWidget(empty, 0, 0)
            return

        cols = 2
        for i, theme in enumerate(themes):
            card = ThemeMarketCard(theme)
            card.download_requested.connect(self._download_theme)
            card.preview_requested.connect(self._preview_theme)
            if theme.get("id") in self._downloaded_ids:
                card.set_downloaded(True)
            self.cards_layout.addWidget(card, i // cols, i % cols)

    def _on_market_error(self, error: str):
        self.progress.setVisible(False)
        ThemedMessageBox.warning(self, "加载失败", f"无法加载主题市场: {error}")

    def _download_theme(self, theme_data: dict):
        theme_id = theme_data.get("id")
        if not theme_id:
            return

        theme_copy = dict(theme_data)
        theme_copy["is_builtin"] = False
        theme_copy.pop("downloads", None)
        theme_copy.pop("likes", None)
        theme_copy.pop("category", None)

        if self._mgr.save_custom_theme(theme_id, theme_copy):
            self._downloaded_ids.add(theme_id)
            self._mgr.apply_theme(theme_id, animate=True)
            self.theme_downloaded.emit(theme_id)
            ThemedMessageBox.information(
                self, "下载成功",
                f"主题「{theme_data.get('name')}」已下载并应用！"
            )
            self._refresh_card_states()
        else:
            ThemedMessageBox.warning(self, "下载失败", "无法保存主题文件")

    def _preview_theme(self, theme_data: dict):
        from ..theme.style_builder import StyleSheetBuilder
        from PyQt6.QtWidgets import QApplication

        builder = StyleSheetBuilder()
        stylesheet = builder.build(theme_data)

        app = QApplication.instance()
        if app:
            app.setStyleSheet(stylesheet)

        reply = ThemedMessageBox.question(
            self, "主题预览",
            f"正在预览「{theme_data.get('name')}」主题。\n是否应用此主题？",
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._download_theme(theme_data)
        else:
            self._mgr.apply_theme(self._mgr.get_current_theme_id(), animate=False)

    def _refresh_card_states(self):
        for i in range(self.cards_layout.count()):
            item = self.cards_layout.itemAt(i)
            if item and isinstance(item.widget(), ThemeMarketCard):
                theme = item.widget()._theme_data
                if theme.get("id") in self._downloaded_ids:
                    item.widget().set_downloaded(True)

    def _upload_theme(self):
        reply = ThemedMessageBox.information(
            self, "上传主题",
            "主题上传功能即将上线！\n\n"
            "届时您可以：\n"
            "• 分享您精心调配的自定义主题\n"
            "• 与其他用户交流配色方案\n"
            "• 获取社区反馈并迭代改进\n\n"
            "敬请期待！"
        )

    def closeEvent(self, event):
        super().closeEvent(event)
