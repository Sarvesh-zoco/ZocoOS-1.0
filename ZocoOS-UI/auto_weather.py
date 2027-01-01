import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = "import threading, urllib.request\n" + open(p).read()

c = c.replace('self.load_wp();', 'self.wx = "Detecting..."; self.load_wp(); self.upd_wx();')
wx_fn = '''    def upd_wx(self):
        def job():
            try:
                city = urllib.request.urlopen("http://ip-api.com", timeout=5).read().decode().strip() or "Local"
                temp = urllib.request.urlopen(f"https://wttr.in{city}?format=%c%t", timeout=5).read().decode().strip().replace("+", "")
                if city and temp and "<" not in temp: self.wx = f"{temp} {city}"
            except Exception:
                if self.wx == "Detecting...": self.wx = "Offline"
        threading.Thread(target=job, daemon=True).start()
        QTimer.singleShot(900000, self.upd_wx)

    def tick(self):'''

c = c.replace("    def tick(self):", wx_fn)
c = c.replace('🌤 Chennai 29°C', '{self.wx}')
open(p, "w").write(c)
print("Enabled automatic location-based live weather!")
