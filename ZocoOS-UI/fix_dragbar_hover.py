p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

# Remove accidentally injected enterEvent/leaveEvent inside DragBar
parts = c.split("class DragBar(QFrame):")
parts[1] = parts[1].replace('    def enterEvent(self, e):\n        self.setText(self.item["name"]); super().enterEvent(e)\n    def leaveEvent(self, e):\n        self.setText(""); super().leaveEvent(e)\n', '')
c = "class DragBar(QFrame):".join(parts)

# Give Task Mgr a guaranteed fallback system icon if org.gnome.SystemMonitor isn't in the active theme
c = c.replace('return QIcon()', 'return QIcon.fromTheme("system-run")')
open(p, "w").write(c)
print("Fixed DragBar & Task Mgr icon!")
