p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

# 1. Point Task Mgr & App Manager to native PyQt6 zoco_sys_apps.py
c = c.replace('elif cmd == "open_editor": subprocess.Popen(["python3", f"{BASE}/zoco_apps_qt.py", "studio"])',
              'elif cmd == "open_editor": subprocess.Popen(["python3", f"{BASE}/zoco_apps_qt.py", "studio"])\n        elif cmd == "open_task_mgr": subprocess.Popen(["python3", f"{BASE}/zoco_sys_apps.py", "task"])\n        elif cmd == "open_app_mgr": subprocess.Popen(["python3", f"{BASE}/zoco_sys_apps.py", "apps"])')

# 2. Add Lock button & Apps pill on Top Bar
c = c.replace('zen_b = QPushButton("👁 Zen");',
              'apps_b = QPushButton("📦 Apps"); apps_b.setStyleSheet("background:#1e2330;color:#c084fc;border-radius:10px;padding:3px 9px;font-weight:bold;"); apps_b.clicked.connect(lambda: self.run_cmd("open_app_mgr")); bl.addWidget(apps_b)\n        lock_b = QPushButton("🔒"); lock_b.setStyleSheet("background:#1e2330;color:#fbbf24;border-radius:10px;padding:3px 8px;font-weight:bold;"); lock_b.clicked.connect(self.lock_os); bl.addWidget(lock_b)\n        zen_b = QPushButton("👁 Zen");')

# 3. Add Floating Battery + Chennai Weather Glass Pill & Lock Screen Overlay
widgets_code = '''self.hud = DragNote(self.cv); self.hud.setGeometry(self.W-310, 52, 295, 58); self.hud.setStyleSheet("background:rgba(18,18,18,0.62);border:1px solid #38bdf8;border-radius:14px;")
        hl = QHBoxLayout(self.hud); self.hud_lbl = QLabel("🔋 Checking...  |  🌤 Chennai"); self.hud_lbl.setStyleSheet("color:#f8fafc;font-weight:bold;font-size:11px;background:transparent;"); hl.addWidget(self.hud_lbl)
        self.lock_ov = QFrame(self.cv); self.lock_ov.setGeometry(0, 0, self.W, self.H); self.lock_ov.setStyleSheet("background:rgba(10,12,18,0.92);"); self.lock_ov.hide()
        ll = QVBoxLayout(self.lock_ov); ll.setAlignment(Qt.AlignmentFlag.AlignCenter); self.lclk = QLabel("11:32"); self.lclk.setStyleSheet("font-size:64px;font-weight:bold;color:#38bdf8;background:transparent;"); ll.addWidget(self.lclk)
        self.lpin = QLineEdit(); self.lpin.setEchoMode(QLineEdit.EchoMode.Password); self.lpin.setPlaceholderText("Enter PIN (1234) & Press Enter"); self.lpin.setFixedWidth(260); self.lpin.setStyleSheet("background:#1e2330;color:white;padding:10px;border-radius:12px;font-size:14px;")
        self.lpin.returnPressed.connect(lambda: (self.lock_ov.hide(), self.lpin.clear()) if self.lpin.text() in ("1234", "") else self.lpin.clear()); ll.addWidget(self.lpin)
        self.load_wp();'''

c = c.replace('self.load_wp();', widgets_code)
open(p, "w").write(c)
print("Wired Task Manager, App Manager, Lock Screen & Weather/Battery HUD!")
