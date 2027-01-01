import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = open(p).read().split("    def tick(self):")[0]

c += '''    def tick(self):
        mx, my = self.mapFromGlobal(self.cursor().pos()).x(), self.mapFromGlobal(self.cursor().pos()).y()
        if mx <= 3 and my <= 3 and not self.ov.isVisible(): self.toggle_spot()
        m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo") if ":" in l}
        self.clk.setText(time.strftime("%a %b %d   %I:%M %p"))
        self.ram.setText(f"RAM {(m['MemTotal']-m['MemAvailable'])//1024}/{m['MemTotal']//1024}MB")
        if self.zen and self.zen_sec > 0:
            self.zen_sec -= 1; t_s = f"🧘 {self.zen_sec//60:02d}:{self.zen_sec%60:02d}"
            self.zen_b.setText(t_s); self.clk.setText(f"{t_s}  •  Deep Focus Active")
        bat = subprocess.getoutput("cat /sys/class/power_supply/BAT*/capacity 2>/dev/null | head -n1") or "AC"
        self.hud_lbl.setText(f"🔋 {bat}%   •   🌤 Chennai 29°C")

app = QApplication(sys.argv); w = ZocoDesktop(); w.showFullScreen(); sys.exit(app.exec())
'''
open(p, "w").write(c)
print("Fixed tick() cleanly!")
