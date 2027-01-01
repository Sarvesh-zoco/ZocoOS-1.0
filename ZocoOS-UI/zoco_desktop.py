from zoco_settings_pro import launch_ios_settings
from zoco_storage import launch_storage_ui
from zoco_files import launch_nautilus_tk
import tkinter as tk
from tkinter import filedialog
import subprocess, time, os
import json
APPS_DB = os.path.expanduser("~/ZocoOS-UI/apps.json")
GX, GY = 115, 100
if not os.path.isfile(APPS_DB):
    json.dump([
        {"name": "Terminal", "icon": " >_ \nTerminal", "color": "#38bdf8", "cmd": "open_terminal", "gx": 0, "gy": 0},
        {"name": "Files", "icon": " [D]\nFiles", "color": "#f59e0b", "cmd": "open_files", "gx": 0, "gy": 1},
        {"name": "Code Studio", "icon": " { }\nCode Studio", "color": "#c084fc", "cmd": "open_editor", "gx": 0, "gy": 2},
        {"name": "Task Mgr", "icon": " |||\nTask Mgr", "color": "#34d399", "cmd": "open_task_mgr", "gx": 0, "gy": 3},
        {"name": "Chrome", "icon": " (O)\nChrome", "color": "#60a5fa", "cmd": "google-chrome", "gx": 0, "gy": 4}
    ], open(APPS_DB, "w"), indent=2)


root = tk.Tk()
root.title("ZocoOS GNU/Linux 1.0")
W, H = root.winfo_screenwidth(), root.winfo_screenheight()
root.attributes("-type", "splash"); root.geometry(f"{W}x{H-34}+0+34"); root.configure(bg="#121212")

def win_btn(parent, text, bg, hover_bg, fg="#f8fafc", accent="#38bdf8", **kw):
    px, py = kw.pop("padx", 10), kw.pop("pady", 3)
    fnt = kw.pop("font", ("Sans", 9, "bold"))
    wrap = tk.Frame(parent, bg="#2e3440", padx=1, pady=1)
    b = tk.Button(wrap, text=text, bg=bg, fg=fg, activebackground=hover_bg, activeforeground="white",
                  font=fnt, padx=px, pady=py, relief="flat", bd=0, highlightthickness=0, cursor="hand2", **kw)
    b.pack(fill="both", expand=True)
    b.bind("<Enter>", lambda e: (b.config(bg=hover_bg), wrap.config(bg=accent)))
    b.bind("<Leave>", lambda e: (b.config(bg=bg), wrap.config(bg="#2e3440")))
    wrap.bind = b.bind
    return wrap

def open_terminal():
    env = os.environ.copy()
    env["PROMPT_COMMAND"] = r'PS1="\[\e[1;32m\]sarvam@zocoos\[\e[0m\]:\[\e[1;34m\]\w\[\e[0m\]\$ "'
    term_bin = "gnome-terminal" if subprocess.call(["which", "gnome-terminal"], stdout=subprocess.DEVNULL) == 0 else "xfce4-terminal"
    subprocess.Popen([term_bin, "--working-directory=" + os.path.expanduser("~/ZocoOS-Home"), "--title=sarvam@zocoos: ~"], env=env)

def open_editor(filepath=None):
    w = tk.Toplevel(root); w.title(f"Code Studio - {filepath or 'untitled.py'}"); w.geometry("640x440+190+100"); w.configure(bg="#0f172a")
    cur_f = [filepath]; bar = tk.Frame(w, bg="#1e293b"); bar.pack(fill="x", padx=6, pady=4)
    ed = tk.Text(w, bg="#020617", fg="#e2e8f0", insertbackground="white", font=("Monospace", 10), relief="flat"); ed.pack(fill="both", expand=True, padx=8, pady=(0, 8))
    ed.insert("1.0", open(filepath, errors="ignore").read() if filepath and os.path.isfile(filepath) else "# ZocoOS Python Script\nprint('Hello ZocoOS!')\n")
    def save_f():
        f = cur_f[0] or filedialog.asksaveasfilename(initialdir=os.path.expanduser("~/ZocoOS-Home"))
        if f: cur_f[0] = f; open(f, "w").write(ed.get("1.0", "end-1c")); w.title(f"Code Studio - {f}")
    win_btn(bar, "  Save  ", "#059669", "#10b981", command=save_f).pack(side="left", padx=4, pady=3)
    win_btn(bar, "  Run Python  ", "#3584e4", "#62a0ea", command=lambda: (open("/tmp/run.py","w").write(ed.get("1.0","end")), subprocess.Popen("python3 /tmp/run.py", shell=True))).pack(side="left", padx=4, pady=3)

def open_files(path=os.path.expanduser("~/ZocoOS-Home")):
    return launch_nautilus_tk(root, win_btn, open_editor, path)
def _old_files(path=os.path.expanduser("~/ZocoOS-Home")):
    w = tk.Toplevel(root); w.title("File Explorer"); w.geometry("600x420+210+110"); w.configure(bg="#0f172a")
    nav = tk.Frame(w, bg="#1e293b"); nav.pack(fill="x", padx=8, pady=6)
    lb = tk.Listbox(w, bg="#020617", fg="#e2e8f0", font=("Monospace", 10), relief="flat", selectbackground="#3584e4"); lb.pack(fill="both", expand=True, padx=8, pady=(0, 8))
    cur = [path]
    def load(p):
        cur[0] = p; lb.delete(0, "end"); lb.insert("end", "..")
        for f in sorted(os.listdir(p)): lb.insert("end", f + ("/" if os.path.isdir(os.path.join(p, f)) else ""))
    for p in ["/", os.path.expanduser("~/ZocoOS-Home"), os.path.expanduser("~/ZocoOS-UI"), "/tmp"]:
        win_btn(nav, os.path.basename(p) or "/", "#334155", "#475569", padx=10, pady=3, command=lambda x=p: load(x)).pack(side="left", padx=3, pady=3)
    lb.bind("<Double-Button-1>", lambda e: (lambda s: load(os.path.dirname(cur[0]) if s==".." else os.path.join(cur[0], s.rstrip("/"))) if os.path.isdir(os.path.dirname(cur[0]) if s==".." else os.path.join(cur[0], s.rstrip("/"))) else open_editor(os.path.join(cur[0], s)))(lb.get(lb.curselection())) if lb.curselection() else None); load(path)

def open_settings():
    w = tk.Toplevel(root);  w.title("ZocoOS Settings"); w.geometry("460x320+260+150"); w.configure(bg="#0f172a")
    tk.Label(w, text="ZocoOS GNU/Linux 1.0  |  System & Theme", fg="#38bdf8", bg="#0f172a", font=("Sans", 11, "bold")).pack(pady=12)
    for name, bgc in [("Midnight Slate (Default)", "#121212"), ("Debian Sapphire", "#0c192c"), ("Deep Obsidian", "#09090b"), ("Forest Emerald", "#061814")]:
        win_btn(w, name, "#1e293b", "#334155", pady=6, command=lambda c=bgc: (root.configure(bg=c), desktop.configure(bg=c))).pack(fill="x", padx=24, pady=4)

def open_storage():
    return launch_storage_ui(root, win_btn)
def _old_storage():
    w = tk.Toplevel(root); w.title("ZocoOS Memory & Storage Manager"); w.geometry("760x480+180+90"); w.configure(bg="#0f172a")
    hdr = tk.Label(w, text="  Memory & Storage Telemetry", fg="#38bdf8", bg="#0f172a", font=("Sans", 12, "bold")); hdr.pack(anchor="w", padx=12, pady=(10, 4))
    info = tk.Text(w, bg="#020617", fg="#e2e8f0", font=("Monospace", 10), relief="flat", height=16); info.pack(fill="both", expand=True, padx=14, pady=6)
    bar = tk.Frame(w, bg="#0f172a"); bar.pack(fill="x", padx=14, pady=(0, 12))
    def refresh():
        if not w.winfo_exists(): return
        mem = subprocess.getoutput("free -h")
        disk = subprocess.getoutput("df -h / /home 2>/dev/null | uniq")
        heavy = subprocess.getoutput("du -sh ~/* 2>/dev/null | sort -hr | head -n 8")
        info.delete("1.0", "end")
        info.insert("1.0", f"=== RAM & SWAP MEMORY ===\n{mem}\n\n=== DISK PARTITIONS ===\n{disk}\n\n=== LARGEST FOLDERS IN HOME ===\n{heavy}")
    win_btn(bar, "  Refresh Stats  ", "#3584e4", "#62a0ea", pady=6, command=refresh).pack(side="left", padx=4)
    win_btn(bar, "  Clean /tmp & Pip Cache  ", "#059669", "#10b981", pady=6, command=lambda: (subprocess.run("rm -rf ~/.cache/pip/* /tmp/*.py 2>/dev/null", shell=True), refresh())).pack(side="left", padx=4)
    win_btn(bar, "  Inspect Partitions (lsblk)  ", "#334155", "#475569", pady=6, command=lambda: (info.delete("1.0","end"), info.insert("1.0", subprocess.getoutput("lsblk -f")))).pack(side="right", padx=4)
    refresh()

def open_task_mgr():
    w = tk.Toplevel(root);  w.title("Task Manager"); w.geometry("540x360+240+130"); w.configure(bg="#0f172a")
    txt = tk.Text(w, bg="#020617", fg="#38bdf8", font=("Monospace", 9), relief="flat"); txt.pack(fill="both", expand=True, padx=8, pady=8)
    def ref():
        if w.winfo_exists(): txt.delete("1.0", "end"); txt.insert("1.0", subprocess.getoutput("ps -eo pid,comm,%mem,%cpu --sort=-%mem | head -n 16")); w.after(2000, ref)
    ref()
desktop = tk.Frame(root, bg="#121212"); desktop.pack(fill="both", expand=True, padx=22, pady=22)
apps = [
    (" >_ \nTerminal", "Terminal", "#38bdf8", open_terminal),
    (" [D]\nFiles", "Files", "#f59e0b", open_files),
    (" { }\nCode Studio", "Code Studio", "#c084fc", open_editor),
    (" |||\nTask Mgr", "Task Mgr", "#34d399", open_task_mgr),
    (" (O)\nChrome", "Chrome", "#60a5fa", lambda: subprocess.Popen("google-chrome", shell=True)),
]
builtins = {"open_terminal": open_terminal, "open_files": open_files, "open_editor": open_editor, "open_task_mgr": open_task_mgr, "open_storage": open_storage, "open_settings": open_settings}
app_list = json.load(open(APPS_DB))
def save_apps(): json.dump(app_list, open(APPS_DB, "w"), indent=2)
def spawn_card(item):
    card = tk.Frame(desktop, bg="#18181b", highlightbackground="#1e293b", highlightthickness=1)
    card.place(x=10 + item["gx"]*GX, y=10 + item["gy"]*GY)
    fn = builtins.get(item["cmd"], lambda c=item["cmd"]: subprocess.Popen(c, shell=True))
    b = win_btn(card, item["icon"], "#18181b", "#1e293b", fg=item["color"], font=("Sans", 9, "bold"), width=9, height=3, accent=item["color"])
    b.pack(); st = [0, 0, False]
    b.bind("<ButtonPress-1>", lambda e, s=st: (s.__setitem__(0, e.x), s.__setitem__(1, e.y), s.__setitem__(2, False)))
    b.bind("<B1-Motion>", lambda e, c=card, s=st: (s.__setitem__(2, True), c.place(x=max(0, c.winfo_x()+e.x-s[0]), y=max(0, c.winfo_y()+e.y-s[1]))) if abs(e.x-s[0])+abs(e.y-s[1])>4 else None)
    def on_rel(e, c=card, it=item, f=fn, s=st):
        if not s[2]: f(); return
        it["gx"], it["gy"] = max(0, round((c.winfo_x()-10)/GX)), max(0, round((c.winfo_y()-10)/GY))
        c.place(x=10 + it["gx"]*GX, y=10 + it["gy"]*GY); save_apps()
    b.bind("<ButtonRelease-1>", on_rel)
for it in app_list: spawn_card(it)

tb_win = tk.Toplevel(root); tb_win.overrideredirect(True); tb_win.attributes("-topmost", True); tb_win.geometry(f"{W}x36+0+0")
tb = tk.Frame(tb_win, bg="#121212", height=36, highlightbackground="#2b2b2b", highlightthickness=1); tb.pack(fill="both", expand=True)
grip = tk.Label(tb, text=" ⋮⋮ ", fg="#64748b", bg="#121212", font=("Sans", 11, "bold"), cursor="fleur"); grip.pack(side="left", padx=(4, 0))
tb_drag = [0, 0]
grip.bind("<Button-1>", lambda e: tb_drag.__setitem__(0, e.x_root - tb_win.winfo_x()) or tb_drag.__setitem__(1, e.y_root - tb_win.winfo_y()))
def move_tb(e):
    nx, ny = max(0, min(W-600, e.x_root - tb_drag[0])), max(0, min(H-36, e.y_root - tb_drag[1]))
    if ny < 25: nx, ny = 0, 0
    elif ny > H - 60: nx, ny = 0, H - 36
    tb_win.geometry(f"{W}x36+{nx}+{ny}")
grip.bind("<B1-Motion>", move_tb)
menu_open = [False]; sm_win = tk.Toplevel(root); sm_win.overrideredirect(True); sm_win.attributes("-topmost", True); sm_win.withdraw()
sm = tk.Frame(sm_win, bg="#18181b", highlightbackground="#3584e4", highlightthickness=1, padx=8, pady=8); sm.pack(fill="both", expand=True)
def toggle_start():
    if menu_open[0]: sm_win.withdraw(); menu_open[0] = False
    else: py = tb_win.winfo_y() + 40 if tb_win.winfo_y() < H//2 else tb_win.winfo_y() - 365; sm_win.geometry(f"250x360+8+{py}"); sm_win.deiconify(); menu_open[0] = True
win_btn(tb, " 🌀 Activities ", "#1f121e", "#d70a53", fg="#ff4d8d", accent="#d70a53", font=("Sans", 9, "bold"), padx=8, pady=2, command=toggle_start).pack(side="left", padx=4, pady=3)
for tile, name, col, fn in apps:
    win_btn(sm, f"  {name}", "#222226", "#303036", fg=col, anchor="w", font=("Sans", 9, "bold"), pady=5, command=lambda f=fn: (toggle_start(), f())).pack(fill="x", pady=2)
    win_btn(tb, name, "#1a1f2c", "#252d3d", fg="#e2e8f0", accent=col, font=("Sans", 8, "bold"), padx=8, pady=2, command=fn).pack(side="left", padx=2, pady=3)

# __TAIL__pwr_open = [False]; pw_win = tk.Toplevel(root); pw_win.overrideredirect(True); pw_win.attributes("-topmost", True); pw_win.withdraw()
pwr_open = [False]; pw_win = tk.Toplevel(root); pw_win.overrideredirect(True); pw_win.attributes("-topmost", True); pw_win.withdraw()
pw = tk.Frame(pw_win, bg="#18181b", highlightbackground="#ef4444", highlightthickness=1, padx=8, pady=8); pw.pack(fill="both", expand=True)
win_btn(pw, "  Exit ZocoOS UI  ", "#222226", "#35353b", anchor="w", pady=5, command=root.destroy).pack(fill="x", pady=2)
win_btn(pw, "  Restart Desktop  ", "#222226", "#35353b", anchor="w", pady=5, command=lambda: (root.destroy(), subprocess.Popen(["python3", os.path.expanduser("~/ZocoOS-UI/zoco_desktop.py")]))).pack(fill="x", pady=2)
win_btn(pw, "  System Power Off  ", "#451218", "#dc2626", fg="#fca5a5", anchor="w", pady=5, command=lambda: subprocess.Popen("systemctl poweroff", shell=True)).pack(fill="x", pady=2)
def toggle_pwr():
    if pwr_open[0]: pw_win.withdraw(); pwr_open[0] = False
    else: py = tb_win.winfo_y() + 40 if tb_win.winfo_y() < H//2 else tb_win.winfo_y() - 145; pw_win.geometry(f"200x140+{W-208}+{py}"); pw_win.deiconify(); pwr_open[0] = True

win_btn(tb, " ⏻ ", "#2a1218", "#dc2626", fg="#fca5a5", accent="#ef4444", font=("Sans", 9, "bold"), padx=7, pady=2, command=toggle_pwr).pack(side="right", padx=(2, 8), pady=3)
win_btn(tb, " ᛒ BT ", "#1a1f2c", "#252d3d", fg="#60a5fa", accent="#38bdf8", font=("Sans", 8, "bold"), padx=7, pady=2, command=lambda: subprocess.Popen(["python3", os.path.expanduser("~/ZocoOS-UI/zoco_settings_qt.py"), "Bluetooth"])).pack(side="right", padx=2, pady=3)
win_btn(tb, " 📶 Wi-Fi ", "#1a1f2c", "#252d3d", fg="#34d399", accent="#10b981", font=("Sans", 8, "bold"), padx=7, pady=2, command=lambda: subprocess.Popen(["python3", os.path.expanduser("~/ZocoOS-UI/zoco_settings_qt.py"), "Wi-Fi"])).pack(side="right", padx=2, pady=3)
ram_lbl = tk.Label(tb, text="", fg="#9ca3af", bg="#121212", font=("Sans", 8, "bold")); ram_lbl.pack(side="right", padx=8)

tray = tk.Label(tb, text="", fg="#f3f4f6", bg="#121212", font=("Sans", 9, "bold"), cursor="hand2"); tray.place(relx=0.5, rely=0.5, anchor="center")
tray_open = [False]; tw = tk.Toplevel(root); tw.overrideredirect(True); tw.attributes("-topmost", True); tw.withdraw()
tf = tk.Frame(tw, bg="#18181b", highlightbackground="#38bdf8", highlightthickness=1, padx=12, pady=12); tf.pack(fill="both", expand=True)
tk.Label(tf, text=time.strftime("%A, %d %B %Y"), fg="#38bdf8", bg="#18181b", font=("Sans", 10, "bold")).pack(pady=(0, 6))
ce = tk.Entry(tf, bg="#121212", fg="white", insertbackground="white", font=("Monospace", 10), relief="flat"); ce.pack(fill="x", ipady=4); ce.insert(0, "25 * 48")
cr = tk.Label(tf, text="= 1200  (Enter)", fg="#4ade80", bg="#18181b", font=("Monospace", 9)); cr.pack(pady=4)
ce.bind("<Return>", lambda e: cr.config(text=f"= {eval(ce.get(), {'__builtins__': None}, {})}"))
def toggle_tray(e=None):
    if tray_open[0]: tw.withdraw(); tray_open[0] = False
    else: py = tb_win.winfo_y() + 40 if tb_win.winfo_y() < H//2 else tb_win.winfo_y() - 155; tw.geometry(f"290x150+{(W-290)//2}+{py}"); tw.deiconify(); tray_open[0] = True
tray.bind("<Button-1>", toggle_tray)
def tick():
    m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo") if ":" in l}
    tray.config(text=time.strftime("%a %b %d   %I:%M %p"))
    ram_lbl.config(text=f"RAM {(m['MemTotal']-m['MemAvailable'])//1024}/{m['MemTotal']//1024}MB")
    root.after(1500, tick)
tick(); root.mainloop()
