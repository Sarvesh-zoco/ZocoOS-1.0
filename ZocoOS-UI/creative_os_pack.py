import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = open(p).read()

dock_code = '''self.bdock = QFrame(self.cv); self.bdock.setStyleSheet("background:rgba(20,24,34,0.86);border:1px solid #38bdf8;border-radius:20px;"); bdl = QHBoxLayout(self.bdock); bdl.setContentsMargins(10, 4, 10, 4); bdl.setSpacing(8)
        for it in self.apps:
            b = QPushButton(); b.setIcon(get_icon(it["name"])); b.setIconSize(QSize(32, 32)); b.setToolTip(it["name"]); b.setStyleSheet("QPushButton{background:transparent;border:none;padding:4px;border-radius:10px;}QPushButton:hover{background:rgba(255,255,255,0.14);}")
            b.clicked.connect(lambda _, cmd=it["cmd"]: self.run_cmd(cmd)); bdl.addWidget(b)
        wb = QPushButton("🪟"); wb.setToolTip("Restore Minimized Windows"); wb.setStyleSheet("color:#38bdf8;font-size:18px;background:transparent;border:none;padding:4px;"); wb.clicked.connect(self.restore_wins); bdl.addWidget(wb)
        self.bdock.adjustSize(); self.bdock.move((self.W - self.bdock.width())//2, self.H - self.bdock.height() - 10)
        self.load_wp();'''

c = c.replace("self.load_wp();", dock_code)
c = c.replace("def toggle_zen(self):",
              "def restore_wins(self):\n        for line in subprocess.getoutput('wmctrl -l').splitlines():\n            wid = line.split()[0]; subprocess.Popen(['wmctrl', '-i', '-a', wid])\n\n    def toggle_zen(self):")
open(p, "w").write(c)
print("Added Floating Bottom Dock & Minimized Window Restorer!")
