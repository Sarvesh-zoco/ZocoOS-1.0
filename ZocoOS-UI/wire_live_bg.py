import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = "from zoco_live_bg import NeuralCanvas\n" + open(p).read()

c = c.replace("self.bg = QLabel(self.cv); self.bg.setGeometry(0, 0, self.W, self.H); self.bg.lower()",
              "self.bg = QLabel(self.cv); self.bg.setGeometry(0, 0, self.W, self.H); self.bg.lower()\n        self.ncanvas = NeuralCanvas(self.cv); self.ncanvas.setGeometry(0, 0, self.W, self.H); self.ncanvas.lower()")
c = c.replace("self.bg.setPixmap(pm);", "self.ncanvas.hide(); self.bg.setPixmap(pm);")
c = c.replace("self.clk.setText(", "mx, my = self.mapFromGlobal(self.cursor().pos()).x(), self.mapFromGlobal(self.cursor().pos()).y()\n        if mx <= 3 and my <= 3 and not self.ov.isVisible(): self.toggle_spot()\n        self.clk.setText(")

open(p, "w").write(c)
print("Added Interactive Neural Constellation Wallpaper & Top-Left Activities Hot-Corner!")
