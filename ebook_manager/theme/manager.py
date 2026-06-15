import json
import os
import copy
from pathlib import Path
from typing import Dict, Optional, List

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QObject, pyqtSignal, QPropertyAnimation, QEasingCurve, QVariantAnimation
from PyQt6.QtGui import QColor

from .builtin_themes import BUILTIN_THEMES
from .style_builder import StyleSheetBuilder


def _hex_to_rgb(hex_color: str) -> tuple:
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 8:
        return (int(hex_color[0:2], 16), int(hex_color[2:4], 16),
                int(hex_color[4:6], 16), int(hex_color[6:8], 16))
    return (int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16))


def _rgb_to_hex(rgb: tuple) -> str:
    if len(rgb) == 4:
        return "#{:02x}{:02x}{:02x}{:02x}".format(
            int(rgb[0]), int(rgb[1]), int(rgb[2]), int(rgb[3])
        )
    return "#{:02x}{:02x}{:02x}".format(int(rgb[0]), int(rgb[1]), int(rgb[2]))


def _lerp_color(color1: str, color2: str, t: float) -> str:
    rgb1 = _hex_to_rgb(color1)
    rgb2 = _hex_to_rgb(color2)
    result = tuple(a + (b - a) * t for a, b in zip(rgb1, rgb2))
    return _rgb_to_hex(result)


class ThemeManager(QObject):
    theme_changed = pyqtSignal(str)
    theme_list_changed = pyqtSignal()

    _instance: Optional["ThemeManager"] = None

    def __init__(self):
        super().__init__()
        self._current_theme_id: str = "light"
        self._current_theme: dict = {}
        self._custom_themes: Dict[str, dict] = {}
        self._themes_dir: Optional[Path] = None
        self._style_builder = StyleSheetBuilder()
        self._transition_animation: Optional[QVariantAnimation] = None
        self._transition_from: Optional[dict] = None

    @classmethod
    def instance(cls) -> "ThemeManager":
        if cls._instance is None:
            cls._instance = ThemeManager()
        return cls._instance

    def initialize(self, base_dir: Optional[Path] = None):
        if base_dir is None:
            base_dir = Path(__file__).parent.parent.parent / "themes"
        self._themes_dir = base_dir
        self._themes_dir.mkdir(parents=True, exist_ok=True)
        self._load_custom_themes()
        self._load_last_theme()

    def _load_custom_themes(self):
        if not self._themes_dir or not self._themes_dir.exists():
            return
        for f in self._themes_dir.glob("*.json"):
            if f.stem in BUILTIN_THEMES:
                continue
            try:
                with open(f, "r", encoding="utf-8") as fp:
                    theme_data = json.load(fp)
                theme_data["is_builtin"] = theme_data.get("is_builtin", False)
                self._custom_themes[f.stem] = theme_data
            except Exception:
                continue

    def _load_last_theme(self):
        config_file = self._themes_dir / "active_theme.json" if self._themes_dir else None
        if config_file and config_file.exists():
            try:
                with open(config_file, "r", encoding="utf-8") as fp:
                    data = json.load(fp)
                theme_id = data.get("theme_id", "light")
                self.apply_theme(theme_id, animate=False)
                return
            except Exception:
                pass
        self.apply_theme("light", animate=False)

    def _save_last_theme(self):
        if not self._themes_dir:
            return
        config_file = self._themes_dir / "active_theme.json"
        try:
            with open(config_file, "w", encoding="utf-8") as fp:
                json.dump({"theme_id": self._current_theme_id}, fp, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def get_all_themes(self) -> Dict[str, dict]:
        result = {}
        for tid, theme in BUILTIN_THEMES.items():
            result[tid] = copy.deepcopy(theme)
        for tid, theme in self._custom_themes.items():
            result[tid] = copy.deepcopy(theme)
        return result

    def get_theme(self, theme_id: str) -> Optional[dict]:
        if theme_id in BUILTIN_THEMES:
            return copy.deepcopy(BUILTIN_THEMES[theme_id])
        if theme_id in self._custom_themes:
            return copy.deepcopy(self._custom_themes[theme_id])
        return None

    def get_current_theme(self) -> dict:
        return copy.deepcopy(self._current_theme)

    def get_current_theme_id(self) -> str:
        return self._current_theme_id

    def is_builtin(self, theme_id: str) -> bool:
        return theme_id in BUILTIN_THEMES

    def apply_theme(self, theme_id: str, animate: bool = True):
        theme = self.get_theme(theme_id)
        if theme is None:
            return False

        old_theme = self._current_theme if self._current_theme else theme

        self._current_theme_id = theme_id
        self._current_theme = copy.deepcopy(theme)

        app = QApplication.instance()
        if app is None:
            return False

        if animate and old_theme:
            self._animate_transition(old_theme, theme)
        else:
            stylesheet = self._style_builder.build(theme)
            app.setStyleSheet(stylesheet)

        self._save_last_theme()
        self.theme_changed.emit(theme_id)
        return True

    def _animate_transition(self, from_theme: dict, to_theme: dict, duration: int = 300):
        if self._transition_animation:
            self._transition_animation.stop()

        self._transition_from = copy.deepcopy(from_theme)
        to_theme_copy = copy.deepcopy(to_theme)

        self._transition_animation = QVariantAnimation(self)
        self._transition_animation.setDuration(duration)
        self._transition_animation.setStartValue(0.0)
        self._transition_animation.setEndValue(1.0)
        self._transition_animation.setEasingCurve(QEasingCurve.Type.InOutCubic)

        def on_value_changed(value):
            t = value
            interpolated = self._interpolate_theme(self._transition_from, to_theme_copy, t)
            stylesheet = self._style_builder.build(interpolated)
            app = QApplication.instance()
            if app:
                app.setStyleSheet(stylesheet)

        self._transition_animation.valueChanged.connect(on_value_changed)
        self._transition_animation.start()

    def _interpolate_theme(self, t1: dict, t2: dict, t: float) -> dict:
        result = copy.deepcopy(t2)
        colors1 = t1.get("colors", {})
        colors2 = t2.get("colors", {})
        for key in colors2:
            if key in colors1:
                try:
                    result["colors"][key] = _lerp_color(colors1[key], colors2[key], t)
                except Exception:
                    pass
        return result

    def save_custom_theme(self, theme_id: str, theme_data: dict) -> bool:
        if theme_id in BUILTIN_THEMES:
            return False
        if not self._themes_dir:
            return False

        theme_data["is_builtin"] = False
        theme_data.setdefault("name", theme_id)
        theme_data.setdefault("description", "")
        theme_data.setdefault("author", "User")
        theme_data.setdefault("version", "1.0")

        self._custom_themes[theme_id] = copy.deepcopy(theme_data)

        try:
            file_path = self._themes_dir / f"{theme_id}.json"
            with open(file_path, "w", encoding="utf-8") as fp:
                json.dump(theme_data, fp, indent=2, ensure_ascii=False)
            self.theme_list_changed.emit()
            return True
        except Exception:
            return False

    def delete_custom_theme(self, theme_id: str) -> bool:
        if theme_id in BUILTIN_THEMES:
            return False
        if theme_id not in self._custom_themes:
            return False
        if theme_id == self._current_theme_id:
            self.apply_theme("light", animate=False)

        del self._custom_themes[theme_id]

        if self._themes_dir:
            file_path = self._themes_dir / f"{theme_id}.json"
            try:
                if file_path.exists():
                    file_path.unlink()
            except Exception:
                pass

        self.theme_list_changed.emit()
        return True

    def get_color(self, color_name: str, default: str = "#000000") -> str:
        return self._current_theme.get("colors", {}).get(color_name, default)

    def is_dark(self) -> bool:
        bg = self.get_color("background", "#ffffff")
        try:
            r, g, b = _hex_to_rgb(bg)[:3]
            luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
            return luminance < 0.5
        except Exception:
            return False
