import re
code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

grid_engine = '''import json
APPS_DB = os.path.expanduser("~/ZocoOS-UI/apps.json")
GX, GY = 145, 115
if not os.path.isfile(APPS_DB):
    json.dump([
        {"name": "Terminal", "icon": " >_ \\nTerminal", "color": "#38bdf8", "cmd": "open_terminal", "gx": 0, "gy": 0},
        {"name": "Files", "icon": " [D]\\nFiles", "color": "#f59e0b", "cmd": "open_files", "gx": 0, "gy": 1},
        {"name": "Code Studio", "icon": " { }\\nCode Studio", "color": "#c084fc", "cmd": "open_editor", "gx": 0, "gy": 2},
        {"name": "Task Mgr", "icon": " |||\\nTask Mgr", "color": "#34d399", "cmd": "open_task_mgr", "gx": 0, "gy": 3},
        {"name": "Chrome", "icon": " (O)\\nChrome", "color": "#60a5fa", "cmd": "google-chrome", "gx": 0, "gy": 4}
    ], open(APPS_DB, "w"), indent=2)
'''
code = code.replace("import subprocess, time, os", "import subprocess, time, os\n" + grid_engine)

old_loop = re.search(r'for i, \(tile, name, col, fn\) in enumerate\(apps\):.*?\n\n', code, re.S).group(0)
new_loop = '''builtins = {"open_terminal": open_terminal, "open_files": open_files, "open_editor": open_editor, "open_task_mgr": open_task_mgr, "open_settings": open_settings}
app_list = json.load(open(APPS_DB))
def save_apps(): json.dump(app_list, open(APPS_DB, "w"), indent=2)
def spawn_card(item):
    card = tk.Frame(desktop, bg="#131c2e", highlightbackground="#1e293b", highlightthickness=1)
    card.place(x=10 + item["gx"]*GX, y=10 + item["gy"]*GY)
    fn = builtins.get(item["cmd"], lambda c=item["cmd"]: subprocess.Popen(c, shell=True))
    b = win_btn(card, item["icon"], "#131c2e", "#1e293b", fg=item["color"], font=("Sans", 11, "bold"), width=12, height=4)
    b.pack(); st = [0, 0, False]
    b.bind("<ButtonPress-1>", lambda e, s=st: (s.__setitem__(0, e.x), s.__setitem__(1, e.y), s.__setitem__(2, False)))
    b.bind("<B1-Motion>", lambda e, c=card, s=st: (s.__setitem__(2, True), c.place(x=max(0, c.winfo_x()+e.x-s[0]), y=max(0, c.winfo_y()+e.y-s[1]))) if abs(e.x-s[0])+abs(e.y-s[1])>4 else None)
    def on_rel(e, c=card, it=item, f=fn, s=st):
        if not s[2]: f(); return
        it["gx"], it["gy"] = max(0, round((c.winfo_x()-10)/GX)), max(0, round((c.winfo_y()-10)/GY))
        c.place(x=10 + it["gx"]*GX, y=10 + it["gy"]*GY); save_apps()
    b.bind("<ButtonRelease-1>", on_rel)
for it in app_list: spawn_card(it)

'''
code = code.replace(old_loop, new_loop)
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Block-by-block grid engine installed!")
