import os, glob
p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

c = c.replace("from PyQt6.QtCore import Qt, QTimer", "from PyQt6.QtCore import Qt, QTimer, QSize")
c = c.replace("from PyQt6.QtGui import QPixmap", "from PyQt6.QtGui import QPixmap, QIcon")

icon_helper = '''def get_real_icon(name):
    theme_map = {"Terminal": "utilities-terminal", "Files": "system-file-manager", "Code Studio": "accessories-text-editor", "Task Mgr": "utilities-system-monitor", "Chrome": "google-chrome"}
    ic = QIcon.fromTheme(theme_map.get(name, name.lower()))
    if not ic.isNull(): return ic
    for pat in ["/usr/share/icons/hicolor/48x48/apps/google-chrome.png", "/usr/share/pixmaps/google-chrome.png"]:
        if name == "Chrome" and os.path.isfile(pat): return QIcon(pat)
    return QIcon()

'''
c = c.replace("class DragTile(QPushButton):", icon_helper + "class DragTile(QPushButton):")
c = c.replace('super().__init__(item["icon"], parent);',
              'super().__init__(item["name"], parent); ic = get_real_icon(item["name"]);\n        if not ic.isNull(): self.setIcon(ic); self.setIconSize(QSize(36, 36))')

open(p, "w").write(c)
print("Loaded real Debian system icons including official Chrome logo!")
