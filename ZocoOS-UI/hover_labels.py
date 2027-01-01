p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

c = c.replace('"Task Mgr": "utilities-system-monitor"', '"Task Mgr": "org.gnome.SystemMonitor"')
c = c.replace('super().__init__(item["name"], parent);', 'super().__init__("", parent);')

hover_methods = '''    def enterEvent(self, e):
        self.setText(self.item["name"]); super().enterEvent(e)
    def leaveEvent(self, e):
        self.setText(""); super().leaveEvent(e)
    def mousePressEvent(self, e):'''

c = c.replace("    def mousePressEvent(self, e):", hover_methods)
open(p, "w").write(c)
print("Desktop icons now show clean icon-only tiles until hovered!")
