from PyQt6.QtWidgets import (
    QMessageBox, QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QSizePolicy, QWidget
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QIcon, QPixmap, QPainterPath, QFont

from .manager import ThemeManager


class ThemedMessageBox(QMessageBox):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_theme_style()

    def _apply_theme_style(self):
        mgr = ThemeManager.instance()
        c = mgr.get_current_theme().get("colors", {})
        s = mgr.get_current_theme().get("spacing", {})

        bg = c.get("surface", "#ffffff")
        text = c.get("text", "#1e1e1e")
        border = c.get("border", "#dddddd")
        radius = s.get("border_radius_large", 6)

        self.setStyleSheet(f"""
            QMessageBox {{
                background-color: {bg};
                color: {text};
            }}
            QMessageBox QLabel {{
                background-color: transparent;
                color: {text};
            }}
            QPushButton {{
                background-color: {c.get("surface", "#ffffff")};
                color: {c.get("text", "#1e1e1e")};
                border: 1px solid {c.get("border", "#dddddd")};
                border-radius: {s.get("border_radius", 4)}px;
                padding: {s.get("padding_small", 4)}px {s.get("padding", 8)}px;
                min-width: 80px;
            }}
            QPushButton:hover {{
                background-color: {c.get("hover", "#f0f7ff")};
                border-color: {c.get("accent", "#4a9eff")};
            }}
            QPushButton:pressed {{
                background-color: {c.get("accent", "#4a9eff")};
                color: {c.get("accent_text", "#ffffff")};
            }}
        """)

    def paintEvent(self, event):
        opt = super().paintEvent(event)
        return opt

    @staticmethod
    def information(parent, title, text,
                     buttons=QMessageBox.StandardButton.Ok,
                     defaultButton=QMessageBox.StandardButton.NoButton):
        box = ThemedMessageBox(QMessageBox.Icon.Information, title, text, buttons, parent)
        box.setDefaultButton(defaultButton)
        return box.exec()

    @staticmethod
    def warning(parent, title, text,
                buttons=QMessageBox.StandardButton.Ok,
                defaultButton=QMessageBox.StandardButton.NoButton):
        box = ThemedMessageBox(QMessageBox.Icon.Warning, title, text, buttons, parent)
        box.setDefaultButton(defaultButton)
        return box.exec()

    @staticmethod
    def critical(parent, title, text,
                 buttons=QMessageBox.StandardButton.Ok,
                 defaultButton=QMessageBox.StandardButton.NoButton):
        box = ThemedMessageBox(QMessageBox.Icon.Critical, title, text, buttons, parent)
        box.setDefaultButton(defaultButton)
        return box.exec()

    @staticmethod
    def question(parent, title, text,
                 buttons=QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                 defaultButton=QMessageBox.StandardButton.NoButton):
        box = ThemedMessageBox(QMessageBox.Icon.Question, title, text, buttons, parent)
        box.setDefaultButton(defaultButton)
        return box.exec()

    @staticmethod
    def about(parent, title, text):
        box = ThemedMessageBox(QMessageBox.Icon.Information, title, text,
                               QMessageBox.StandardButton.Ok, parent)
        return box.exec()


class IconHelper:
    @staticmethod
    def create_colored_icon(base_icon: QIcon, color: str, size: QSize = QSize(16, 16)) -> QIcon:
        pixmap = base_icon.pixmap(size)
        result = QPixmap(size)
        result.fill(Qt.GlobalColor.transparent)

        painter = QPainter(result)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
        painter.drawPixmap(0, 0, pixmap)

        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        painter.fillRect(result.rect(), QColor(color))

        painter.end()
        return QIcon(result)

    @staticmethod
    def create_text_icon(text: str, color: str, size: QSize = QSize(24, 24),
                         font_size: int = 14) -> QIcon:
        pixmap = QPixmap(size)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        font = QFont()
        font.setPointSize(font_size)
        painter.setFont(font)
        painter.setPen(QColor(color))
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, text)

        painter.end()
        return QIcon(pixmap)

    @staticmethod
    def create_svg_like_icon(shape: str, color: str, size: QSize = QSize(16, 16)) -> QIcon:
        pixmap = QPixmap(size)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(color))

        padding = 2
        rect = pixmap.rect().adjusted(padding, padding, -padding, -padding)

        if shape == "circle":
            painter.drawEllipse(rect)
        elif shape == "square":
            painter.drawRoundedRect(rect, 2, 2)
        elif shape == "check":
            path = QPainterPath()
            w = rect.width()
            h = rect.height()
            path.moveTo(rect.left(), rect.top() + h * 0.5)
            path.lineTo(rect.left() + w * 0.35, rect.top() + h * 0.8)
            path.lineTo(rect.right(), rect.top() + h * 0.2)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(color), 2, Qt.PenStyle.SolidLine,
                                Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            painter.drawPath(path)

        painter.end()
        return QIcon(pixmap)

    @staticmethod
    def get_adapted_icon(base_icon: QIcon, dark: bool = False,
                         size: QSize = QSize(16, 16)) -> QIcon:
        color = "#ffffff" if dark else "#1e1e1e"
        return IconHelper.create_colored_icon(base_icon, color, size)

    @staticmethod
    def get_themed_icon(base_icon: QIcon) -> QIcon:
        mgr = ThemeManager.instance()
        return IconHelper.get_adapted_icon(base_icon, mgr.is_dark())
