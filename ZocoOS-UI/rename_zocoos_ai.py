import os
BASE = os.path.expanduser("~/ZocoOS-UI")

mp = f"{BASE}/zoco_media_ai.py"
mc = open(mp).read().replace("Zoco Commerce", "ZocoOS AI").replace("🛒  ZocoOS AI  •  Business, Inventory & Sales Hub", "🧠  ZocoOS AI  •  System & Code Assistant")
open(mp, "w").write(mc)

dp = f"{BASE}/zoco_qt_desktop.py"
open(dp, "w").write(open(dp).read().replace("🛒 Commerce", "🧠 ZocoOS AI"))
print("Updated standalone assistant to 🧠 ZocoOS AI & kept ✨ Zoco AI inside Zoco Office!")
