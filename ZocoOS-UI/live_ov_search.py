import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = open(p).read()

live_fn = '''    def filter_ov(self, txt):
        q = txt.strip().lower()
        if not q: self.ov_res.setText("Type an app name (Word, Excel, Chrome), math (25*48), or shell command"); return
        hits = [a["name"] for a in self.apps if q in a["name"].lower()]
        if hits: self.ov_res.setText("Matches (Press Enter):  " + "   •   ".join(hits)); return
        try: self.ov_res.setText(f"= {eval(q, {'__builtins__': None}, {})}")
        except Exception: self.ov_res.setText(f"Run command: {txt}")

    def toggle_zen(self):'''

c = c.replace("    def toggle_zen(self):", live_fn)
c = c.replace("ovl.addWidget(self.ov_in, alignment=Qt.AlignmentFlag.AlignCenter)",
              'self.ov_in.textChanged.connect(self.filter_ov); ovl.addWidget(self.ov_in, alignment=Qt.AlignmentFlag.AlignCenter); self.ov_res = QLabel("Type an app name, math, or command"); self.ov_res.setStyleSheet("color:#38bdf8;font-weight:bold;font-size:12px;"); ovl.addWidget(self.ov_res, alignment=Qt.AlignmentFlag.AlignCenter)')
open(p, "w").write(c)
print("Added real-time live search & instant calculator preview to ZocoOS Activities!")
