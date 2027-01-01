import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = open(p).read()

ov_code = '''self.ov = QFrame(self.cv); self.ov.setGeometry(0, 38, self.W, self.H-38); self.ov.setStyleSheet("background:rgba(12,14,20,0.88);"); self.ov.hide()
        ovl = QVBoxLayout(self.ov); ovl.setContentsMargins(60, 24, 60, 24); ovl.setSpacing(22)
        self.ov_in = QLineEdit(); self.ov_in.setFixedWidth(440); self.ov_in.setPlaceholderText("🔍  Type to search apps or run command..."); self.ov_in.setStyleSheet("background:#262933;color:white;border:1px solid #475569;border-radius:18px;padding:9px 18px;font-size:13px;")
        self.ov_in.returnPressed.connect(lambda: (self.sin.setText(self.ov_in.text()), self.ov.hide(), self.run_spot())); ovl.addWidget(self.ov_in, alignment=Qt.AlignmentFlag.AlignCenter)
        ws_row = QHBoxLayout(); ws_row.setSpacing(18)
        for i in range(1, 5):
            card = QPushButton(f"🖥  Screen {i}\\n\\nWorkspace {i} Preview\\n(Click to Switch)"); card.setFixedSize(260, 165)
            card.setStyleSheet("QPushButton{background:#181c26;color:#f8fafc;border:2px solid #38bdf8;border-radius:16px;font-size:13px;font-weight:bold;}QPushButton:hover{background:#1e293b;border:2px solid #34d399;}")
            card.clicked.connect(lambda _, x=i: (self.switch_ws(x), self.ov.hide())); ws_row.addWidget(card)
        ovl.addLayout(ws_row); ovl.addStretch()
        dock = QFrame(); dock.setStyleSheet("background:rgba(30,34,44,0.92);border:1px solid #3f4656;border-radius:20px;padding:6px;"); dl = QHBoxLayout(dock)
        for it in self.apps:
            db = QPushButton(); db.setIcon(get_icon(it["name"])); db.setIconSize(QSize(40, 40)); db.setToolTip(it["name"]); db.setStyleSheet("background:transparent;border:none;padding:6px;")
            db.clicked.connect(lambda _, cmd=it["cmd"]: (self.ov.hide(), self.run_cmd(cmd))); dl.addWidget(db)
        ovl.addWidget(dock, alignment=Qt.AlignmentFlag.AlignCenter)
        self.load_wp();'''

c = c.replace("self.load_wp();", ov_code)
c = c.replace("def toggle_spot(self): self.spot.setVisible(not self.spot.isVisible()); self.spot.raise_(); self.sin.setFocus()",
              "def toggle_spot(self): self.ov.setVisible(not self.ov.isVisible()); self.ov.raise_(); self.ov_in.setFocus()")
open(p, "w").write(c)
print("Upgraded 🌀 Activities to full-screen 4-Workspace Carousel + Floating Bottom Dock!")
