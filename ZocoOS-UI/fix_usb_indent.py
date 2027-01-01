import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
lines = open(p).readlines()
clean = [l for l in lines if "usbs = [os.path.join" not in l and "if usbs: self.hud_lbl" not in l and "else: self.hud_lbl" not in l]
c = "".join(clean)
c = c.replace('bat = subprocess.getoutput("cat /sys/class/power_supply/BAT*/capacity 2>/dev/null | head -n1") or "AC"',
              'bat = subprocess.getoutput("cat /sys/class/power_supply/BAT*/capacity 2>/dev/null | head -n1") or "AC"\n        usbs = [os.path.join(r, d) for r in ("/media/sarvam", "/run/media/sarvam", "/media/user") if os.path.isdir(r) for d in os.listdir(r)]\n        self.hud_lbl.setText(f"💾 USB: {os.path.basename(usbs[0])}  •  🔋 {bat}%" if usbs else f"🔋 {bat}%   •   {self.wx}")')
open(p, "w").write(c)
print("Fixed USB sensing indentation cleanly!")
