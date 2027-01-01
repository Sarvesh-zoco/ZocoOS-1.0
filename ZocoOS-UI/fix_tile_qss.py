p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

c = c.replace('self.setStyleSheet(f"QPushButton#Tile { background: transparent; border: none; border-radius: 14px; font-weight: bold; font-size: 11px; }',
              'self.setStyleSheet(f"QPushButton#Tile {{ color: {item[\'color\']}; background: transparent; border: none; }}')

open(p, "w").write(c)
print("Fixed f-string braces!")
