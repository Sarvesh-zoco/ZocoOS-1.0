import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = open(p).read()

old_ctx = '''    def contextMenuEvent(self, e):
        m = QMenu(self); m.setStyleSheet("QMenu{background:#18181b;color:white;border:1px solid #38bdf8;}")
        m.addAction("Set Image Wallpaper...", self.pick_wp); m.addAction("Open Spotlight (Alt+Space)", self.toggle_spot); m.exec(e.globalPos())'''

new_ctx = '''    def contextMenuEvent(self, e):
        m = QMenu(self); m.setStyleSheet("QMenu{background:#151923;color:white;border:1px solid #38bdf8;border-radius:8px;padding:4px;}")
        m.addAction("📄 New Zoco Word Document", lambda: self.run_cmd("open_word"))
        m.addAction("📊 New Zoco Excel Workbook", lambda: self.run_cmd("open_excel"))
        m.addAction("📽 New Zoco PowerPoint Deck", lambda: self.run_cmd("open_ppt"))
        m.addSeparator()
        m.addAction("🖼 Change Desktop Wallpaper...", self.pick_wp)
        m.addAction("🔍 Open Zoco Spotlight (Alt+Space)", self.toggle_spot)
        m.addAction("ℹ️ About ZocoOS", lambda: subprocess.Popen(["python3", f"{BASE}/zoco_about_qt.py"]))
        m.exec(e.globalPos())'''

open(p, "w").write(c.replace(old_ctx, new_ctx))
print("Upgraded desktop right-click context menu!")
