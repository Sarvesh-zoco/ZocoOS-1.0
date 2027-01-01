import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = open(p).read()

c = c.replace("QLineEdit, QProgressBar)", "QLineEdit, QProgressBar, QSlider)")
cc_ui = '''self.cc = QFrame(self.cv); self.cc.setGeometry(self.W-335, 44, 320, 250); self.cc.setStyleSheet("background:rgba(18,21,30,0.94);border:1px solid #38bdf8;border-radius:18px;padding:10px;"); self.cc.hide()
        ccl = QVBoxLayout(self.cc); ccl.addWidget(QLabel("⚡ ZocoOS Quick Control Center"))
        r_tg = QHBoxLayout()
        for lbl, fn in [("📶 Wi-Fi", lambda: subprocess.Popen(["python3", f"{BASE}/zoco_settings_qt.py", "Wi-Fi"])),
                        ("ᛒ Bluetooth", lambda: subprocess.Popen(["python3", f"{BASE}/zoco_settings_qt.py", "Bluetooth"])),
                        ("🧘 Zen Focus", self.toggle_zen)]:
            b = QPushButton(lbl); b.setStyleSheet("background:#1e293b;color:#f8fafc;border-radius:10px;padding:8px;font-weight:bold;"); b.clicked.connect(fn); r_tg.addWidget(b)
        ccl.addLayout(r_tg)
        ccl.addWidget(QLabel("🔊 Master Volume")); vs = QSlider(Qt.Orientation.Horizontal); vs.setRange(0, 100); vs.setValue(75)
        vs.valueChanged.connect(lambda v: subprocess.Popen(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{v}%"])); ccl.addWidget(vs)
        ab_b = QPushButton("ℹ️  About ZocoOS (Sarvesh Mahadevan)"); ab_b.setStyleSheet("background:#2563eb;color:white;border-radius:10px;padding:7px;font-weight:bold;")
        ab_b.clicked.connect(lambda: (self.cc.hide(), subprocess.Popen(["python3", f"{BASE}/zoco_about_qt.py"]))); ccl.addWidget(ab_b)
        self.load_wp();'''

c = c.replace("self.load_wp();", cc_ui)
c = c.replace('b = QPushButton(lbl); b.setStyleSheet("background:#1e2330;color:#e2e8f0;border-radius:10px;padding:3px 8px;font-weight:bold;font-size:11px;"); b.clicked.connect(lambda _, t=tab: subprocess.Popen(["python3", f"{BASE}/zoco_settings_qt.py", t])); bl.addWidget(b)',
              'b = QPushButton(lbl); b.setStyleSheet("background:#1e2330;color:#e2e8f0;border-radius:10px;padding:3px 8px;font-weight:bold;font-size:11px;"); b.clicked.connect(lambda: (self.cc.setVisible(not self.cc.isVisible()), self.cc.raise_())); bl.addWidget(b)')
open(p, "w").write(c)
print("Added Quick Settings Control Center & About ZocoOS!")
