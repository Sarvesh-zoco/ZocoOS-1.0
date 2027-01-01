p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

c = c.replace(')} ") self.ram.setText(', ')}"); self.ram.setText(')
c = c.replace('02d}") self.ram.setText(', '02d}"); self.ram.setText(')
c = c.replace('t.start(1500)', 't.start(1000)')

open(p, "w").write(c)
print("Fixed line 140 syntax & 1-second Zen timer!")
