import sys
from PySide6.QtWidgets import QApplication, QWidget

from janela import Ui_Form

app = QApplication(sys.argv)

janela = QWidget()

ui = Ui_Form()
ui.setupUi(janela)

janela.show()

sys.exit(app.exec())