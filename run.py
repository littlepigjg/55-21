import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from ebook_manager.ui.main_window import MainWindow
from ebook_manager.theme import ThemeManager


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("电子书元数据管理器")
    app.setStyle("Fusion")

    themes_dir = Path(__file__).parent / "themes"
    theme_mgr = ThemeManager.instance()
    theme_mgr.initialize(themes_dir)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
