import re
p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

c = re.sub(r'QPushButton#Tile \{[^}]+\}',
           'QPushButton#Tile { background: transparent; border: none; border-radius: 14px; font-weight: bold; font-size: 11px; }', c)
c = c.replace('background: rgba(34,38,48,0.95);', 'background: rgba(24, 24, 27, 0.72);')

open(p, "w").write(c)
print("Desktop icons are now completely borderless and transparent at rest!")
