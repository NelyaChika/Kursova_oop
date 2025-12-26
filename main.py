import sys
import ctypes
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QLineEdit, QComboBox, QPushButton, QTextEdit, QMessageBox, QCheckBox)

class UserData(ctypes.Structure):
    _fields_ = [("weight", ctypes.c_float), ("height", ctypes.c_float),
                ("age", ctypes.c_int), ("gender", ctypes.c_int),
                ("goal", ctypes.c_int), ("location", ctypes.c_int),
                ("has_dumbbells", ctypes.c_int), ("has_barbell", ctypes.c_int),
                ("has_rope", ctypes.c_int), ("days_per_week", ctypes.c_int)]

lib = ctypes.CDLL('./backend.dll')
lib.generate_plan.restype = ctypes.c_char_p
lib.generate_plan.argtypes = [UserData]

class WorkoutApp(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setWindowTitle('Ultimate Workout Planner')
        layout = QVBoxLayout()

        # Ряд: Вага, Зріст, Вік
        row1 = QHBoxLayout()
        self.w_in = QLineEdit(); self.w_in.setPlaceholderText("Вага (кг)")
        self.h_in = QLineEdit(); self.h_in.setPlaceholderText("Зріст (см)")
        self.a_in = QLineEdit(); self.a_in.setPlaceholderText("Вік")
        row1.addWidget(self.w_in); row1.addWidget(self.h_in); row1.addWidget(self.a_in)
        layout.addLayout(row1)

        # Стать та Ціль
        self.gen_cb = QComboBox(); self.gen_cb.addItems(["Жінка", "Чоловік"])
        self.goal_cb = QComboBox(); self.goal_cb.addItems(["Схуднення", "Сила"])
        layout.addWidget(QLabel("Стать та Ціль:"))
        layout.addWidget(self.gen_cb); layout.addWidget(self.goal_cb)

        # Локація та Дні
        layout.addWidget(QLabel("Місце та інтенсивність:"))
        self.loc_cb = QComboBox(); self.loc_cb.addItems(["Вдома", "У залі"])
        self.days_cb = QComboBox(); self.days_cb.addItems(["1", "2", "3", "4", "5", "6", "7"])
        layout.addWidget(self.loc_cb); layout.addWidget(self.days_cb)

        # Інвентар
        layout.addWidget(QLabel("Наявний інвентар:"))
        self.chk_d = QCheckBox("Гантелі"); self.chk_b = QCheckBox("Штанга"); self.chk_r = QCheckBox("Скакалка")
        layout.addWidget(self.chk_d); layout.addWidget(self.chk_b); layout.addWidget(self.chk_r)

        self.btn = QPushButton('Згенерувати тижневий план')
        self.btn.clicked.connect(self.get_plan)
        layout.addWidget(self.btn)

        self.res_area = QTextEdit()
        layout.addWidget(self.res_area)
        self.setLayout(layout)

    def get_plan(self):
        try:
            data = UserData(
                weight=float(self.w_in.text()), height=float(self.h_in.text()),
                age=int(self.a_in.text()), gender=self.gen_cb.currentIndex(),
                goal=self.goal_cb.currentIndex(), location=self.loc_cb.currentIndex(),
                has_dumbbells=int(self.chk_d.isChecked()), has_barbell=int(self.chk_b.isChecked()),
                has_rope=int(self.chk_r.isChecked()), days_per_week=int(self.days_cb.currentText())
            )
            res = lib.generate_plan(data).decode('utf-8')
            self.res_area.setText(res)
            QMessageBox.information(self, "Готово", "План збережено у workout_plan.txt")
        except:
            QMessageBox.warning(self, "Помилка", "Перевірте правильність введених даних!")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = WorkoutApp(); ex.show()
    sys.exit(app.exec())