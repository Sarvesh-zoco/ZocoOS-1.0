import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = open(p).read()

# 1. Replace instant-close Power button with a real Power Menu (Lock, Restart, Shut Down, Exit)
c = c.replace('pwr.clicked.connect(self.close);', 'pwr.clicked.connect(self.show_power_menu);')
pwr_fn = '''    def show_power_menu(self):
        m = QMenu(self); m.setStyleSheet("QMenu{background:#151923;color:white;border:1px solid #f87171;border-radius:10px;padding:6px;font-weight:bold;}")
        m.addAction("🔒  Lock Screen (Super+L)", self.lock_os)
        m.addAction("⌨️  Keyboard Shortcuts", lambda: subprocess.Popen(["zenity", "--info", "--title=ZocoOS Shortcuts", "--text=Super+H: Minimize | Super+D: Desktop | Super+Arrows: Snap\\nSuper+W/X/P: Word/Excel/PPT | Super+A: ZocoOS AI | Ctrl+1..4: Screens"]))
        m.addSeparator()
        m.addAction("🔄  Restart System", lambda: subprocess.Popen(["systemctl", "reboot"]))
        m.addAction("⏻  Shut Down", lambda: subprocess.Popen(["systemctl", "poweroff"]))
        m.addAction("🚪  Exit ZocoOS UI", self.close)
        m.exec(self.mapToGlobal(self.bar.geometry().bottomRight()))

    def tick(self):'''

c = c.replace("    def tick(self):", pwr_fn)

# 2. Add Screen Brightness Slider to Quick Control Center
c = c.replace('ab_b = QPushButton("ℹ️  About ZocoOS',
              'ccl.addWidget(QLabel("☀️ Display Brightness")); bs = QSlider(Qt.Orientation.Horizontal); bs.setRange(15, 100); bs.setValue(85); bs.valueChanged.connect(lambda v: subprocess.Popen(["brightnessctl", "set", f"{v}%"])); ccl.addWidget(bs)\n        ab_b = QPushButton("ℹ️  About ZocoOS')

open(p, "w").write(c)
print("Added Power Menu (Lock/Restart/Shut Down/Shortcuts) & Screen Brightness Slider!")
