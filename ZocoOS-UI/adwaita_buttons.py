p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

old_pill = 'QPushButton#Pill { background: #1a1f2c; color: #e2e8f0; border: 1px solid #2e3440; border-radius: 12px; padding: 3px 11px; font-weight: bold; font-size: 11px; }'
new_pill = 'QPushButton#Pill { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #343438, stop:1 #26262a); color: #f3f4f6; border: 1px solid #424248; border-top-color: #52525b; border-radius: 8px; padding: 4px 12px; font-weight: bold; font-size: 11px; }'

old_tile = 'QPushButton#Tile { background: rgba(24, 24, 27, 0.88); border: 1px solid #27272a; border-radius: 16px; font-weight: bold; font-size: 11px; }'
new_tile = 'QPushButton#Tile { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(42,42,46,0.92), stop:1 rgba(28,28,32,0.92)); border: 1px solid #3f3f46; border-top-color: #52525b; border-radius: 14px; font-weight: bold; font-size: 11px; padding-top: 6px; }'

c = c.replace(old_pill, new_pill).replace(old_tile, new_tile)
open(p, "w").write(c)
print("Upgraded to realistic Debian Adwaita bevel & gradient buttons!")
