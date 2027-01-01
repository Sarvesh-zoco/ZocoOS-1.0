p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

c = c.replace('"open_task_mgr": f"python3 {UI}/zoco_sys_apps.py task",',
              '"open_task_mgr": f"python3 {UI}/zoco_sys_apps.py task",\n    "open_app_mgr": f"python3 {UI}/zoco_sys_apps.py apps",')

c = c.replace('self.zen_b = QPushButton("🧘 Focus");',
              'apps_b = QPushButton("📦 Apps"); apps_b.setStyleSheet("background:#1e2330;color:#c084fc;border-radius:10px;padding:3px 9px;font-weight:bold;"); apps_b.clicked.connect(lambda: self.run_cmd("open_app_mgr"))\n        lock_b = QPushButton("🔒"); lock_b.setStyleSheet("background:#1e2330;color:#fbbf24;border-radius:10px;padding:3px 8px;font-weight:bold;"); lock_b.clicked.connect(self.lock_os)\n        self.zen_b = QPushButton("👁 Zen");')

c = c.replace('bl.addWidget(self.act_b); bl.addWidget(self.zen_b);',
              'bl.addWidget(self.act_b); bl.addWidget(apps_b); bl.addWidget(lock_b); bl.addWidget(self.zen_b);')

c = c.replace('bl.addWidget(self.hud_lbl); ', '')

lock_and_hud = '''        self.hud = QFrame(self.cv); self.hud.setStyleSheet("background:rgba(18,18,18,0.68);border:1px solid #38bdf8;border-radius:14px;")
        hl = QHBoxLayout(self.hud); hl.setContentsMargins(12, 6, 12, 6); hl.addWidget(self.hud_lbl)
        self.lock_ov = QFrame(self.cv); self.lock_ov.setStyleSheet("background:rgba(10,12,18,0.94);"); self.lock_ov.hide()
        ll = QVBoxLayout(self.lock_ov); ll.setAlignment(Qt.AlignmentFlag.AlignCenter); ll.setSpacing(14)
        self.lclk = QLabel(time.strftime("%I:%M")); self.lclk.setStyleSheet("font-size:64px;font-weight:bold;color:#38bdf8;background:transparent;"); ll.addWidget(self.lclk, alignment=Qt.AlignmentFlag.AlignCenter)
        self.lpin = QLineEdit(); self.lpin.setEchoMode(QLineEdit.EchoMode.Password); self.lpin.setPlaceholderText("Enter PIN (1234 or 20123623) & Press Enter"); self.lpin.setFixedWidth(290); self.lpin.setStyleSheet("background:#1e2330;color:white;padding:10px;border:1px solid #38bdf8;border-radius:12px;font-size:14px;")
        self.lpin.returnPressed.connect(lambda: (self.lock_ov.hide(), self.lpin.clear()) if self.lpin.text() in ("1234", "20123623") else self.lpin.clear()); ll.addWidget(self.lpin, alignment=Qt.AlignmentFlag.AlignCenter)
        self.upd_wx();'''

c = c.replace('        self.upd_wx();', lock_and_hud)

c = c.replace('        self.ov.setGeometry(0, 36, w, h - 36)',
              '        self.hud.setGeometry(w - 310, 52, 295, 44)\n        self.lock_ov.setGeometry(0, 0, w, h)\n        self.ov.setGeometry(0, 36, w, h - 36)')

old_zen = '''    def toggle_zen(self):
        self.zen = not self.zen; self.zen_sec = 1500
        if not self.zen: self.zen_b.setText("🧘 Focus")'''

new_zen = '''    def lock_os(self):
        self.lclk.setText(time.strftime("%I:%M")); self.lock_ov.show(); self.lock_ov.raise_(); self.lpin.setFocus()

    def toggle_zen(self):
        self.zen = not self.zen; self.zen_sec = 1500 if self.zen else 0
        self.note.setVisible(not self.zen)
        for tl in self.tiles: tl.setVisible(not self.zen)
        self.zen_b.setText("🧘 25:00" if self.zen else "👁 Zen")'''

c = c.replace(old_zen, new_zen)
c = c.replace('lambda: subprocess.Popen(["dm-tool", "lock"])', 'self.lock_os')

open(p, "w").write(c)
