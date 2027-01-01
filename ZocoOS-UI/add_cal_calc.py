import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = open(p).read()

c = c.replace("QLineEdit, QProgressBar, QSlider)", "QLineEdit, QProgressBar, QSlider, QCalendarWidget)")
c = c.replace("self.clk = QLabel();", "self.clk = QPushButton(); self.clk.clicked.connect(lambda: (self.cal_pop.setVisible(not self.cal_pop.isVisible()), self.cal_pop.raise_()));")

cal_ui = '''self.cal_pop = QFrame(self.cv); self.cal_pop.setGeometry((self.W-360)//2, 44, 360, 340); self.cal_pop.setStyleSheet("background:rgba(18,21,30,0.96);border:1px solid #38bdf8;border-radius:18px;padding:10px;"); self.cal_pop.hide()
        cpl = QVBoxLayout(self.cal_pop); cal = QCalendarWidget(); cal.setStyleSheet("background:#151923;color:white;"); cpl.addWidget(cal)
        ci = QLineEdit(); ci.setPlaceholderText("Quick Calculator (e.g. 1250 * 1.18) & Enter..."); ci.setStyleSheet("background:#1e293b;color:white;padding:7px;border-radius:8px;")
        co = QLabel("= 0"); co.setStyleSheet("color:#34d399;font-weight:bold;font-size:13px;"); ci.returnPressed.connect(lambda: co.setText(f"= {eval(ci.text(), {'__builtins__':None}, {})}")); cpl.addWidget(ci); cpl.addWidget(co)
        self.wx = "Detecting...";'''

c = c.replace('self.wx = "Detecting...";', cal_ui)
open(p, "w").write(c)
print("Added interactive Calendar & Calculator popup to the top-center Clock Pill!")
