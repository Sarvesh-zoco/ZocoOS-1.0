p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

# Ensure X11/xcb platform plugin is always set before QApplication starts
c = c.replace("import sys, os, json, time, subprocess",
              "import sys, os, json, time, subprocess\nos.environ.setdefault('QT_QPA_PLATFORM', 'xcb')")

# Ensure clean ending from def tick(self): onward
idx = c.find("    def tick(self):")
if idx != -1:
    clean_tail = '''    def tick(self):
        m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo") if ":" in l}
        self.clk.setText(time.strftime("%a %b %d   %I:%M %p"))
        self.ram.setText(f"RAM {(m['MemTotal']-m['MemAvailable'])//1024}/{m['MemTotal']//1024}MB")

app = QApplication(sys.argv); w = ZocoDesktop(); sys.exit(app.exec())
'''
    c = c[:idx] + clean_tail

open(p, "w").write(c)
print("Fixed QT_QPA_PLATFORM=xcb and cleaned zoco_qt_desktop.py!")
