p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

c = c.replace('zen_b = QPushButton("👁 Zen");', 'self.zen_b = QPushButton("👁 Zen"); self.zen_sec = 0;')
c = c.replace('zen_b.setStyleSheet', 'self.zen_b.setStyleSheet').replace('zen_b.clicked.connect', 'self.zen_b.clicked.connect').replace('bl.addWidget(zen_b)', 'bl.addWidget(self.zen_b)')

old_zen = '''    def toggle_zen(self):
        self.zen = not self.zen; self.nc.setVisible(not self.zen)
        for tl in self.tiles: tl.setVisible(not self.zen)'''

new_zen = '''    def toggle_zen(self):
        self.zen = not self.zen; self.zen_sec = 1500 if self.zen else 0
        self.nc.setVisible(not self.zen)
        for tl in self.tiles: tl.setVisible(not self.zen)
        subprocess.Popen(["gsettings", "set", "org.gnome.desktop.notifications", "show-banners", "false" if self.zen else "true"])
        self.zen_b.setText("🧘 25:00" if self.zen else "👁 Zen")'''

c = c.replace(old_zen, new_zen)
c = c.replace('self.clk.setText(time.strftime("%a %b %d   %I:%M %p"));',
              'self.clk.setText(time.strftime("%a %b %d   %I:%M %p"));\n        if self.zen and self.zen_sec > 0: self.zen_sec -= 1; self.zen_b.setText(f"🧘 {self.zen_sec//60:02d}:{self.zen_sec%60:02d}")')

open(p, "w").write(c)
print("Upgraded Zen button to 25-min Focus Timer + Do Not Disturb!")
