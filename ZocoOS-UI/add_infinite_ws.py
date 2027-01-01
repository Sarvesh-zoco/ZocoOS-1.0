p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

# 1. Replace static 4 workspace buttons in top bar with dynamic container + [WS 1, WS 2, +]
old_ws_bar = '''        self.ws_btns = []
        for idx in range(4):
            wb = QPushButton(f"WS {idx+1}")
            wb.setStyleSheet("background:#38bdf8;color:#090b10;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;" if idx == 0 else "background:#1e2330;color:#94a3b8;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;")
            wb.clicked.connect(lambda _, i=idx: self.switch_ws(i))
            bl.addWidget(wb); self.ws_btns.append(wb)'''

new_ws_bar = '''        self.ws_box = QHBoxLayout(); self.ws_box.setSpacing(4)
        self.ws_btns = []
        self.add_ws_btn = QPushButton("＋"); self.add_ws_btn.setToolTip("Add New Workspace")
        self.add_ws_btn.setStyleSheet("background:#1e293b;color:#38bdf8;border:1px solid #38bdf8;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;")
        self.add_ws_btn.clicked.connect(self.add_workspace)
        bl.addLayout(self.ws_box); bl.addWidget(self.add_ws_btn)
        for _ in range(2): self.add_workspace(switch_to=False)
        self.switch_ws(0)'''

c = c.replace(old_ws_bar, new_ws_bar)

# 2. Update Widgets Drawer so workspace switches dynamically match every added workspace
old_wg_ws = '''        for idx in range(4):
            cb = QCheckBox(f"Show Workspace Tab WS {idx+1}"); cb.setChecked(True)
            cb.toggled.connect(lambda v, i=idx: self.ws_btns[i].setVisible(v))
            wgl.addWidget(cb)'''

new_wg_ws = '''        self.wg_ws_box = QVBoxLayout(); self.wg_ws_box.setSpacing(6); wgl.addLayout(self.wg_ws_box)
        for idx in range(len(self.ws_btns)):
            cb = QCheckBox(f"Show Workspace Tab WS {idx+1}"); cb.setChecked(True)
            cb.toggled.connect(lambda v, i=idx: self.ws_btns[i].setVisible(v))
            self.wg_ws_box.addWidget(cb)'''

c = c.replace(old_wg_ws, new_wg_ws)

# 3. Replace switch_ws with add_workspace() + switch_ws() supporting unlimited workspaces
old_switch = '''    def switch_ws(self, idx):
        subprocess.Popen(["wmctrl", "-n", "4"])
        subprocess.Popen(["wmctrl", "-s", str(idx)])
        for i, b in enumerate(self.ws_btns):
            b.setStyleSheet("background:#38bdf8;color:#090b10;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;" if i == idx else "background:#1e2330;color:#94a3b8;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;")'''

new_switch = '''    def add_workspace(self, switch_to=True):
        idx = len(self.ws_btns)
        wb = QPushButton(f"WS {idx+1}")
        wb.setStyleSheet("background:#1e2330;color:#94a3b8;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;")
        wb.clicked.connect(lambda _, i=idx: self.switch_ws(i))
        self.ws_box.addWidget(wb); self.ws_btns.append(wb)
        subprocess.Popen(["wmctrl", "-n", str(len(self.ws_btns))])
        if hasattr(self, "wg_ws_box"):
            cb = QCheckBox(f"Show Workspace Tab WS {idx+1}"); cb.setChecked(True)
            cb.toggled.connect(lambda v, i=idx: self.ws_btns[i].setVisible(v))
            self.wg_ws_box.addWidget(cb)
            self.wg_pop.setFixedHeight(min(620, 290 + len(self.ws_btns) * 28))
        if switch_to: self.switch_ws(idx)

    def switch_ws(self, idx):
        subprocess.Popen(["wmctrl", "-n", str(len(self.ws_btns))])
        subprocess.Popen(["wmctrl", "-s", str(idx)])
        for i, b in enumerate(self.ws_btns):
            b.setStyleSheet("background:#38bdf8;color:#090b10;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;" if i == idx else "background:#1e2330;color:#94a3b8;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;")'''

c = c.replace(old_switch, new_switch)
open(p, "w").write(c)
