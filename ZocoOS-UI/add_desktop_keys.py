import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = open(p).read()

keys = '''QShortcut(QKeySequence("Alt+Space"), self, self.toggle_spot)
        for k, fn in [("Ctrl+1", lambda: self.switch_ws(1)), ("Ctrl+2", lambda: self.switch_ws(2)), ("Ctrl+3", lambda: self.switch_ws(3)), ("Ctrl+4", lambda: self.switch_ws(4)),
                      ("Meta+L", self.lock_os), ("Print", self.take_snap), ("Ctrl+Shift+Escape", lambda: self.run_cmd("open_task_mgr")),
                      ("Ctrl+Alt+T", lambda: self.run_cmd("open_terminal")), ("Meta+E", lambda: self.run_cmd("open_files"))]:
            QShortcut(QKeySequence(k), self, fn)'''

c = c.replace('QShortcut(QKeySequence("Alt+Space"), self, self.toggle_spot)', keys)
open(p, "w").write(c)
print("Added full keyboard shortcuts to ZocoOS!")
