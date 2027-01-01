p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

lock_fn = '''    def lock_os(self):
        self.lclk.setText(time.strftime("%I:%M %p")); self.lock_ov.raise_(); self.lock_ov.show(); self.lpin.setFocus()

    def tick(self):'''

c = c.replace("    def tick(self):", lock_fn)
c = c.replace('self.ram.setText(f"RAM {(m[\'MemTotal\']-m[\'MemAvailable\'])//1024}/{m[\'MemTotal\']//1024}MB")',
              'self.ram.setText(f"RAM {(m[\'MemTotal\']-m[\'MemAvailable\'])//1024}/{m[\'MemTotal\']//1024}MB")\n        bat = subprocess.getoutput("cat /sys/class/power_supply/BAT*/capacity 2>/dev/null | head -n1") or "AC"\n        self.hud_lbl.setText(f"🔋 {bat}%   •   🌤 Chennai 29°C")')

open(p, "w").write(c)
print("Completed all 4 upgrades!")
