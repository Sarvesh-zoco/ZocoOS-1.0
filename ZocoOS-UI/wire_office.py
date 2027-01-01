import json, os
BASE = os.path.expanduser("~/ZocoOS-UI")
apps = json.load(open(f"{BASE}/apps.json"))
apps = [a for a in apps if a["name"] not in ("Zoco Word", "Zoco Excel")]
apps += [{"name": "Zoco Word", "icon": "Zoco Word", "color": "#38bdf8", "cmd": "open_word", "gx": 1, "gy": 0},
         {"name": "Zoco Excel", "icon": "Zoco Excel", "color": "#34d399", "cmd": "open_excel", "gx": 1, "gy": 1}]
json.dump(apps, open(f"{BASE}/apps.json", "w"), indent=2)

p = f"{BASE}/zoco_qt_desktop.py"
c = open(p).read()
c = c.replace('"Chrome": "google-chrome"}', '"Chrome": "google-chrome", "Zoco Word": "x-office-document", "Zoco Excel": "x-office-spreadsheet"}')
c = c.replace('elif cmd == "open_editor": subprocess.Popen(["python3", f"{BASE}/zoco_apps_qt.py", "studio"])',
              'elif cmd == "open_editor": subprocess.Popen(["python3", f"{BASE}/zoco_apps_qt.py", "studio"])\n        elif cmd == "open_word": subprocess.Popen(["python3", f"{BASE}/zoco_office_qt.py", "word"])\n        elif cmd == "open_excel": subprocess.Popen(["python3", f"{BASE}/zoco_office_qt.py", "excel"])')
open(p, "w").write(c)
print("Added Zoco Word & Zoco Excel to ZocoOS!")
