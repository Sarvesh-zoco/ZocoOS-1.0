p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

ws_tabs_code = '''        self.ws_btns = []
        for idx in range(4):
            wb = QPushButton(f"WS {idx+1}")
            wb.setStyleSheet("background:#38bdf8;color:#090b10;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;" if idx == 0 else "background:#1e2330;color:#94a3b8;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;")
            wb.clicked.connect(lambda _, i=idx: self.switch_ws(i))
            bl.addWidget(wb); self.ws_btns.append(wb)
        bl.addStretch();'''

c = c.replace('bl.addWidget(self.zen_b); bl.addStretch();', 'bl.addWidget(self.zen_b);\n' + ws_tabs_code)
c = c.replace('wbtn.clicked.connect(self.ov.hide);', 'wbtn.clicked.connect(lambda _, i=n-1: (self.switch_ws(i), self.ov.hide()));')

switch_fn = '''    def switch_ws(self, idx):
        subprocess.Popen(["wmctrl", "-n", "4"])
        subprocess.Popen(["wmctrl", "-s", str(idx)])
        for i, b in enumerate(self.ws_btns):
            b.setStyleSheet("background:#38bdf8;color:#090b10;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;" if i == idx else "background:#1e2330;color:#94a3b8;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;")

    def toggle_zen(self):'''

c = c.replace('    def toggle_zen(self):', switch_fn)
open(p, "w").write(c)
