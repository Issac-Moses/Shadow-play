from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QIcon
from ui.main_window import MainWindow
import sys

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # Load stylesheet
    try:
        with open('assets/styles/glass_theme.qss', 'r') as f:
            app.setStyleSheet(f.read())
    except:
        pass
    
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())