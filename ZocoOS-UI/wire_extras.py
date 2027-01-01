p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

pills = '''        self.ws = 1; self.ws_b = QPushButton("🖥 WS 1"); self.ws_b.setStyleSheet("background:#1e2330;color:#34d399;border-radius:10px;padding:3px 9px;font-weight:bold;font-size:11px;"); self.ws_b.clicked.connect(self.next_ws); bl.addWidget(self.ws_b)
        snap_b = QPushButton("📸 Snap"); snap_b.setStyleSheet("background:#1e2330;color:#f472b6;border-radius:10px;padding:3px 9px;font-weight:bold;font-size:11px;"); snap_b.clicked.connect(self.take_snap); bl.addWidget(snap_b)
        clip_b = QPushButton("📋 Clip"); clip_b.setStyleSheet("background:#1e2330;color:#38bdf8;border-radius:10px;padding:3px 9px;font-weight:bold;font-size:11px;"); clip_b.clicked.connect(lambda: subprocess.Popen(["python3", f"{BASE}/zoco_extras_qt.py"])); bl.addWidget(clip_b)
        apps_b = QPushButton("📦 Apps");'''

c = c.replace('        apps_b = QPushButton("📦 Apps");', pills)
c = c.replace('        self.load_wp();', '        self.load_wp(); QApplication.clipboard().dataChanged.connect(self.save_clip);')
open(p, "w").write(c)
print("Wired Workspace, Snap & Clipboard buttons!")
