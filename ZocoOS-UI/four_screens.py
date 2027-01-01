import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = open(p).read()

old_ws = 'self.ws_b = QPushButton("🖥 WS 1"); self.ws_b.setStyleSheet("background:#1e2330;color:#34d399;border-radius:10px;padding:3px 8px;font-weight:bold;font-size:11px;"); self.ws_b.clicked.connect(self.next_ws); bl.addWidget(self.ws_b)'
new_ws = '''self.ws_btns = []
        for idx in range(1, 5):
            wb = QPushButton(f"🖥 {idx}"); wb.setFixedWidth(44); wb.clicked.connect(lambda _, x=idx: self.switch_ws(x))
            self.ws_btns.append(wb); bl.addWidget(wb)'''

c = c.replace(old_ws, new_ws)
c = c.replace('self.load_wp();', 'self.load_wp(); self.switch_ws(1); QShortcut(QKeySequence("Ctrl+Alt+Right"), self, lambda: self.switch_ws((self.ws%4)+1)); QShortcut(QKeySequence("Ctrl+Alt+Left"), self, lambda: self.switch_ws(4 if self.ws==1 else self.ws-1));')
c = c.replace('open(NOTE_F, "w").write(self.ed.toPlainText())', 'open(f"{BASE}/notes_{self.ws}.txt", "w").write(self.ed.toPlainText())')

old_next = '''    def next_ws(self):
        self.ws = (self.ws % 3) + 1; self.ws_b.setText(f"🖥 WS {self.ws}")
        for i, tl in enumerate(self.tiles): tl.setVisible((self.ws == 1) or (self.ws == 2 and i < 4) or (self.ws == 3 and i >= 4))'''

new_switch = '''    def switch_ws(self, idx):
        self.ws = idx
        for i, b in enumerate(self.ws_btns, 1):
            b.setStyleSheet(f"background:{'#059669' if i==idx else '#1e2330'};color:{'white' if i==idx else '#34d399'};border-radius:10px;padding:3px 6px;font-weight:bold;font-size:11px;")
        nf = f"{BASE}/notes_{idx}.txt"; self.ed.blockSignals(True)
        self.ed.setPlainText(open(nf).read() if os.path.isfile(nf) else f"Screen {idx} Workspace Notes...")
        self.ed.blockSignals(False)
        for i, tl in enumerate(self.tiles): tl.setVisible(idx == 1 or (idx == 2 and i < 4) or (idx == 3 and 4 <= i < 8) or (idx == 4 and i >= 5))'''

open(p, "w").write(c.replace(old_next, new_switch))
print("Upgraded to 4-Screen Virtual Desktops (🖥 1 | 🖥 2 | 🖥 3 | 🖥 4)!")
