import os
BASE = os.path.expanduser("~/ZocoOS-UI")

# 1. Add USB auto-detection to ZocoDesktop tick()
dp = f"{BASE}/zoco_qt_desktop.py"
dc = open(dp).read()
usb_chk = '''        usbs = [os.path.join(r, d) for r in ("/media/sarvam", "/run/media/sarvam", "/media/user") if os.path.isdir(r) for d in os.listdir(r)]
        if usbs: self.hud_lbl.setText(f"💾 USB: {os.path.basename(usbs[0])}  •  🔋 {bat}%")
        else: self.hud_lbl.setText(f"🔋 {bat}%   •   {self.wx}")'''
dc = dc.replace('self.hud_lbl.setText(f"🔋 {bat}%   •   {self.wx}")', usb_chk)
open(dp, "w").write(dc)

# 2. Show mounted USB drives in ZocoOS Files sidebar & allow browsing them
fp = f"{BASE}/zoco_apps_qt.py"
fc = open(fp).read()
fc = fc.replace('if not os.path.isdir(d) or not os.path.abspath(d).startswith(HOME): return',
                'if not os.path.isdir(d) or not (os.path.abspath(d).startswith(HOME) or os.path.abspath(d).startswith(("/media", "/run/media"))): return')
usb_side = '''        for r in ("/media/sarvam", "/run/media/sarvam", "/media/user"):
            if os.path.isdir(r):
                for u in os.listdir(r):
                    ub = QPushButton(f"💾  {u}"); ub.setStyleSheet("text-align:left;color:#38bdf8;"); ub.clicked.connect(lambda _, p=os.path.join(r, u): self.load_dir(p)); sl.addWidget(ub)
        sl.addStretch();'''
fc = fc.replace('        sl.addStretch();', usb_side)
open(fp, "w").write(fc)
print("Added automatic USB pendrive sensing to ZocoOS Desktop & ZocoOS Files!")
