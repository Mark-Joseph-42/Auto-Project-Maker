import sys
from PyQt6.QtWidgets import QApplication
from ui.main_window import MainWindow
import config

def main():
    app = QApplication(sys.argv)
    app.setApplicationName(config.APP_NAME)
    
    # Apply theme if exists
    if os.path.exists(config.THEME_FILE):
        with open(config.THEME_FILE, "r") as f:
            app.setStyleSheet(f.read())
            
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    import os
    main()
