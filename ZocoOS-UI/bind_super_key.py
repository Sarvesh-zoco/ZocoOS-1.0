import os, subprocess
subprocess.run(["gsettings", "set", "org.gnome.mutter", "overlay-key", ""])

p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = open(p).read()

super_fn = '''    def keyPressEvent(self, e):
        if e.key() in (Qt.Key.Key_Super_L, Qt.Key.Key_Super_R):
            self.toggle_spot()
        super().keyPressEvent(e)

    def contextMenuEvent(self, e):'''

c = c.replace("    def contextMenuEvent(self, e):", super_fn)
c = c.replace("self.spot.setGeometry((self.W-520)//2, 110, 520, 115);",
              "self.spot.setGeometry((self.W-600)//2, 130, 600, 145);")
c = c.replace('self.sin.setPlaceholderText("Zoco Spotlight: app name, math (25*48), or +add <Name> <Cmd>...");',
              'self.sin.setPlaceholderText("🌀 ZocoOS Activities  •  Type any app (Word, Excel, Chrome), math, or command...");')

open(p, "w").write(c)
print("Bound Windows (Super) key directly to ZocoOS Activities!")
