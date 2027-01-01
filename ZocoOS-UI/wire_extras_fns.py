p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

fns = '''    def next_ws(self):
        self.ws = (self.ws % 3) + 1; self.ws_b.setText(f"🖥 WS {self.ws}")
        for i, tl in enumerate(self.tiles): tl.setVisible((self.ws == 1) or (self.ws == 2 and i < 3) or (self.ws == 3 and i >= 2))

    def take_snap(self):
        out = f"{HOME}/Pictures/ZocoSnap_{int(time.time())}.png"
        QApplication.primaryScreen().grabWindow(0).save(out); self.hud_lbl.setText("📸 Saved to Pictures!")

    def save_clip(self):
        txt = QApplication.clipboard().text().strip().replace("\\n", " ")
        if txt: open(f"{BASE}/clip_hist.txt", "a").write(txt[:140] + "\\n")

    def tick(self):'''

c = c.replace("    def tick(self):", fns)
open(p, "w").write(c)
print("Added Workspace, Screenshot & Clipboard engines!")
