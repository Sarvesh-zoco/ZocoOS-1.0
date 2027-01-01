import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = open(p).read()

c = c.replace('self.nc.setGeometry(self.W-575, self.H-355, 560, 340);',
              'np = json.load(open(f"{BASE}/note_pos.json")) if os.path.isfile(f"{BASE}/note_pos.json") else [self.W-568, self.H-422]; self.nc.setGeometry(np[0], np[1], 555, 340);')
c = c.replace('self.move(max(0, min(self.parent().width()-self.width(), self.x()+e.pos().x()-self.dp.x())), max(40, min(self.parent().height()-self.height(), self.y()+e.pos().y()-self.dp.y())))',
              'self.move(max(0, min(self.parent().width()-self.width(), self.x()+e.pos().x()-self.dp.x())), max(40, min(self.parent().height()-self.height(), self.y()+e.pos().y()-self.dp.y()))); json.dump([self.x(), self.y()], open(f"{BASE}/note_pos.json", "w")) if self.width() > 400 else None')

open(p, "w").write(c)
print("Set raised default position above the Bottom Dock & enabled auto-save on drag!")
