code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

# 1. Exact Debian GNOME Terminal palette + vibrant ANSI colors & blinking block cursor
old_xterm = 'subprocess.Popen(["xterm", "-into", str(box.winfo_id()), "-bg", "#020617", "-fg", "#e2e8f0", "-fa", "Monospace", "-fs", "11", "-e", "bash", "-l"])'
new_xterm = '''env = os.environ.copy()
    env["PS1"] = r"\\[\\e[1;32m\\]sarvam@zocoos\\[\\e[0m\\]:\\[\\e[1;34m\\]\\w\\[\\e[0m\\]\\$ "
    subprocess.Popen(["xterm", "-into", str(box.winfo_id()), "-bg", "#1e1e24", "-fg", "#f8fafc", "-cr", "#38bdf8",
                      "-xrm", "XTerm*color2: #4ade80", "-xrm", "XTerm*color4: #60a5fa", "-xrm", "XTerm*color12: #60a5fa",
                      "-fa", "DejaVu Sans Mono", "-fs", "11", "+sb", "-e", "bash", "--norc", "-i"], env=env)'''
code = code.replace(old_xterm, new_xterm)

# 2. Add a built-in Settings & Theme Switcher app to the desktop & taskbar
settings_fn = '''def open_settings():
    w = tk.Toplevel(root); w.title("ZocoOS Settings"); w.geometry("460x320+260+150"); w.configure(bg="#0f172a")
    tk.Label(w, text="ZocoOS GNU/Linux 1.0  |  System & Theme", fg="#38bdf8", bg="#0f172a", font=("Sans", 11, "bold")).pack(pady=12)
    for name, bgc in [("Midnight Slate (Default)", "#0b1120"), ("Debian Sapphire", "#0c192c"), ("Deep Obsidian", "#09090b"), ("Forest Emerald", "#061814")]:
        win_btn(w, name, "#1e293b", "#334155", pady=6, command=lambda c=bgc: (root.configure(bg=c), desktop.configure(bg=c))).pack(fill="x", padx=24, pady=4)

'''
code = code.replace("def open_task_mgr():", settings_fn + "def open_task_mgr():")
code = code.replace('("Task Mgr", "#34d399", open_task_mgr),', '("Task Mgr", "#34d399", open_task_mgr),\n    (" [*]\\nSettings", "Settings", "#f472b6", open_settings),')

open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Upgraded terminal colors & added Settings app!")
