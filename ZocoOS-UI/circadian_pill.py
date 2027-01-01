import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = open(p).read()

c = c.replace('self.clk.setStyleSheet("color:#f8fafc;font-weight:bold;font-size:12px;");',
              'self.clk.setStyleSheet("background:#1e293b;color:#38bdf8;border:1px solid #38bdf8;border-radius:12px;padding:2px 14px;font-weight:bold;font-size:12px;");')
c = c.replace('if self.zen and self.zen_sec > 0: self.zen_sec -= 1; self.zen_b.setText(f"🧘 {self.zen_sec//60:02d}:{self.zen_sec%60:02d}")',
              'if self.zen and self.zen_sec > 0: self.zen_sec -= 1; t_s = f"🧘 {self.zen_sec//60:02d}:{self.zen_sec%60:02d}"; self.zen_b.setText(t_s); self.clk.setText(f"{t_s}  •  Deep Focus Active")')

open(p, "w").write(c)
print("Upgraded Dynamic Clock Pill!")
