import sys, ctypes, os
from datetime import date
from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt

class RawData(ctypes.Structure):
    _fields_ = [("w", ctypes.c_float), ("h", ctypes.c_float), ("g", ctypes.c_int),
                ("d", ctypes.c_int), ("b", ctypes.c_int), ("r", ctypes.c_int), 
                ("t", ctypes.c_int), ("l", ctypes.c_int), ("bk", ctypes.c_int),
                ("days", ctypes.c_int * 7)]

class ProgressData(ctypes.Structure):
    _fields_ = [("currentWeight", ctypes.c_float), ("exercisesCount", ctypes.c_int), ("date", ctypes.c_char * 20)]

class FitnessPro(QWidget):
    def __init__(self):
        super().__init__()
        try:
            self.lib = ctypes.CDLL('./backend.dll')
            self.lib.generate_workout.restype = ctypes.c_char_p
            self.lib.save_progress.restype = ctypes.c_char_p
        except: print("Помилка завантаження backend.dll")
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Smart Fitness Trainer")
        self.resize(550, 650)
        self.setStyleSheet("""
            QWidget { background-color: #f9fff9; color: #1b5e20; font-family: 'Segoe UI'; }
            QTabWidget::pane { border: 1px solid #4caf50; }
            QTabBar::tab { background: #e8f5e9; padding: 10px; border: 1px solid #c8e6c9; }
            QTabBar::tab:selected { background: #4caf50; color: white; }
            QGroupBox { 
                border: 2px solid #4caf50; 
                border-radius: 8px; 
                margin-top: 15px; 
                font-weight: bold; 
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 5px; /* додає простір зліва і справа від тексту */
                top: 10px;    /* піднімає текст над лінією */
                left: 10px;    /* зміщує текст трохи вправо для краси */
            }
            QLabel { font-weight: bold; }
            QCheckBox { color: #000000; font-weight: normal; } 
            QLineEdit, QComboBox, QTextEdit { background: white; border: 1px solid #a5d6a7; color: black; padding: 5px; }
            QPushButton { background-color: #4caf50; color: white; font-weight: bold; padding: 10px; border-radius: 5px; }
            QPushButton:hover { background-color: #388e3c; }
        """)
        layout = QVBoxLayout()
        self.tabs = QTabWidget()
        
        # Вкладка 1: План
        self.plan_tab = QWidget(); self.setup_plan_ui()
        # Вкладка 2: Прогрес
        self.prog_tab = QWidget(); self.setup_prog_ui()
        
        self.tabs.addTab(self.plan_tab, "Скласти план")
        self.tabs.addTab(self.prog_tab, "Відстежити прогрес")
        
        layout.addWidget(self.tabs)
        self.setLayout(layout)

    def setup_plan_ui(self):
        l = QVBoxLayout()
        form = QHBoxLayout()
        self.w_edit = QLineEdit(); self.w_edit.setPlaceholderText("Вага (кг)")
        self.h_edit = QLineEdit(); self.h_edit.setPlaceholderText("Зріст (см)")
        form.addWidget(self.w_edit); form.addWidget(self.h_edit)
        l.addLayout(form)

        l.addWidget(QLabel("Ціль:"))
        self.goal_cb = QComboBox(); self.goal_cb.addItems(["Схуднення", "Силовий тренінг"])
        l.addWidget(self.goal_cb)

        inv = QGroupBox("Наявний інвентар")
        grid = QGridLayout()
        self.c_d = QCheckBox("Гантелі"); self.c_b = QCheckBox("Штанга")
        self.c_r = QCheckBox("Скакалка"); self.c_t = QCheckBox("Доріжка")
        self.c_l = QCheckBox("Лава"); self.c_bk = QCheckBox("Тяга блоку")
        grid.addWidget(self.c_d, 0, 0); grid.addWidget(self.c_b, 0, 1)
        grid.addWidget(self.c_r, 1, 0); grid.addWidget(self.c_t, 1, 1)
        grid.addWidget(self.c_l, 2, 0); grid.addWidget(self.c_bk, 2, 1)
        inv.setLayout(grid); l.addWidget(inv)

        btn = QPushButton("ЗГЕНЕРУВАТИ ПЛАН"); btn.clicked.connect(self.make_plan)
        l.addWidget(btn)
        self.res_txt = QTextEdit(); l.addWidget(self.res_txt)
        self.plan_tab.setLayout(l)

    def setup_prog_ui(self):
        l = QVBoxLayout()
        self.p_w = QLineEdit(); self.p_w.setPlaceholderText("Поточна вага")
        self.p_c = QLineEdit(); self.p_c.setPlaceholderText("Кількість вправ")
        l.addWidget(QLabel("Ваша вага сьогодні:")); l.addWidget(self.p_w)
        l.addWidget(QLabel("Виконано вправ:")); l.addWidget(self.p_c)
        
        btn = QPushButton("ЗБЕРЕГТИ УСПІХ"); btn.clicked.connect(self.save_p)
        l.addWidget(btn)
        self.hist = QTextEdit(); self.hist.setReadOnly(True); l.addWidget(self.hist)
        refresh = QPushButton("ОНОВИТИ ЖУРНАЛ"); refresh.clicked.connect(self.load_p)
        l.addWidget(refresh)
        self.prog_tab.setLayout(l)

    def make_plan(self):
        try:
            d = (ctypes.c_int * 7)(0,0,0,0,0,0,0)
            data = RawData(float(self.w_edit.text()), float(self.h_edit.text()), self.goal_cb.currentIndex(),
                           int(self.c_d.isChecked()), int(self.c_b.isChecked()), int(self.c_r.isChecked()),
                           int(self.c_t.isChecked()), int(self.c_l.isChecked()), int(self.c_bk.isChecked()), d)
            self.res_txt.setText(self.lib.generate_workout(data).decode('utf-8'))
            os.startfile("workout_plan.txt")
        except: QMessageBox.warning(self, "Помилка", "Введіть дані!")

    def save_p(self):
        try:
            today = str(date.today()).encode('utf-8')
            p = ProgressData(float(self.p_w.text()), int(self.p_c.text()), today)
            self.lib.save_progress(p)
            self.load_p()
        except: pass

    def load_p(self):
        if os.path.exists("progress.txt"):
            with open("progress.txt", "r", encoding="utf-8") as f: self.hist.setText(f.read())

if __name__ == "__main__":
    app = QApplication(sys.argv); win = FitnessPro(); win.show(); sys.exit(app.exec())