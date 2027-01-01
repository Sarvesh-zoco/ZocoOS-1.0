import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = open(p).read()

c = c.replace("QLabel, QPushButton,", "QLabel, QPushButton, QToolButton,")
c = c.replace("GX, GY = 115, 102", "GX, GY = 132, 106")

old_icon = '''def get_icon(name):
    mp = {"Terminal": "utilities-terminal", "Files": "system-file-manager", "Code Studio": "accessories-text-editor",
          "Task Mgr": "org.gnome.SystemMonitor", "Chrome": "google-chrome", "Zoco Word": "x-office-document",
          "Zoco Excel": "x-office-spreadsheet", "Zoco PowerPoint": "x-office-presentation"}
    ic = QIcon.fromTheme(mp.get(name, name.lower()))
    if not ic.isNull(): return ic
    if name == "Chrome" and os.path.isfile("/usr/share/pixmaps/google-chrome.png"): return QIcon("/usr/share/pixmaps/google-chrome.png")
    return QIcon.fromTheme("system-run")'''

new_icon = '''def get_icon(name):
    custom = f"{BASE}/icons/{name}.png"
    if os.path.isfile(custom): return QIcon(custom)
    if name == "Chrome" and os.path.isfile("/usr/share/pixmaps/google-chrome.png"): return QIcon("/usr/share/pixmaps/google-chrome.png")
    ic = QIcon.fromTheme(name.lower())
    return ic if not ic.isNull() else QIcon.fromTheme("system-run")'''

c = c.replace(old_icon, new_icon)
c = c.replace("class DragTile(QPushButton):", "class DragTile(QToolButton):")
c = c.replace('super().__init__("", parent);', 'super().__init__(parent); self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly);')
c = c.replace("self.setFixedSize(94, 84);", "self.setFixedSize(122, 92);")
c = c.replace("QPushButton {", "QToolButton {").replace("QPushButton:hover {", "QToolButton:hover {")
c = c.replace("def enterEvent(self, e): self.setText(self.item[\"name\"]); super().enterEvent(e)",
              "def enterEvent(self, e): self.setText(self.item['name']); self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon); super().enterEvent(e)")
c = c.replace("def leaveEvent(self, e): self.setText(\"\"); super().leaveEvent(e)",
              "def leaveEvent(self, e): self.setText(''); self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly); super().leaveEvent(e)")

open(p, "w").write(c)
print("Applied custom logos & wider icon-above-text hover tiles!")
