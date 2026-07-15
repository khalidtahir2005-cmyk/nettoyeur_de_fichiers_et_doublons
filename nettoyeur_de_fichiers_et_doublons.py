import sys
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QGridLayout, QLineEdit, QPushButton
from PyQt6.QtCore import Qt

class Calculator(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle('Calculatrice PyQt6')
        self.setFixedSize(300, 400)
        
        # Style dark modern
        self.setStyleSheet("""
            QWidget { background-color: #202020; }
            QLineEdit { background-color: #303030; color: white; border: none; font-size: 24px; padding: 10px; }
            QPushButton { background-color: #3b3b3b; color: white; font-size: 18px; border-radius: 5px; min-height: 50px; }
            QPushButton:pressed { background-color: #505050; }
        """)
        
        layout = QVBoxLayout()
        self.display = QLineEdit()
        self.display.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.display.setReadOnly(True)
        layout.addWidget(self.display)
        
        grid = QGridLayout()
        buttons = [
            ('7', 0, 0), ('8', 0, 1), ('9', 0, 2), ('/', 0, 3),
            ('4', 1, 0), ('5', 1, 1), ('6', 1, 2), ('*', 1, 3),
            ('1', 2, 0), ('2', 2, 1), ('3', 2, 2), ('-', 2, 3),
            ('C', 3, 0), ('0', 3, 1), ('=', 3, 2), ('+', 3, 3),
        ]
        
        for text, row, col in buttons:
            btn = QPushButton(text)
            if text in ['/', '*', '-', '+', '=']:
                btn.setStyleSheet("background-color: #ff9500; color: white;") # boutonat dial l-7issab b l-limouni
            btn.clicked.connect(self.on_click)
            grid.addWidget(btn, row, col)
            
        layout.addLayout(grid)
        self.setLayout(layout)
        
    def on_click(self):
        sender = self.sender().text()
        current = self.display.text()
        
        if sender == 'C':
            self.display.clear()
        elif sender == '=':
            try:
                result = str(eval(current))
                self.display.setText(result)
            except:
                self.display.setText("Error")
        else:
            self.display.setText(current + sender)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    calc = Calculator()
    calc.show()
    sys.exit(app.exec())
    
