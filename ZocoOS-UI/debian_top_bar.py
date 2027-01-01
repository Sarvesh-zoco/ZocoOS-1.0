import re
code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

# 1. Switch theme accents to Debian Adwaita Dark (#181818 / #1e1e1e / #3584e4 / #d70a53)
code = code.replace('#0b1120', '#1e1e1e').replace('#131c2e', '#262626').replace('#2563eb', '#3584e4').replace('#3b82f6', '#62a0ea')

# 2. Move taskbar to TOP (y=0, height=38px), center Date/Clock, put Activities + apps on left, tray on right
old_tb = re.search(r'tb_win = tk\.Toplevel\(root\).*?tick\(\); root\.mainloop\(\)', code, re.S).group(0)
new_tb = '''tb_win = tk.Toplevel(root); tb_win.overrideredirect(True); tb_win.attributes("-topmost", True); tb_win.geometry(f"{W}x38+0+0")
tb = tk.Frame(tb_win, bg="#181818", height=38, highlightbackground="#2b2b2b", highlightthickness=1); tb.pack(fill="both", expand=True)
menu_open = [False]; sm_win = tk.Toplevel(root); sm_win.overrideredirect(True); sm_win.attributes("-topmost", True); sm_win.withdraw()
sm = tk.Frame(sm_win, bg="#242424", highlightbackground="#3584e4", highlightthickness=1, padx=8, pady=8); sm.pack(fill="both", expand=True)
def toggle_start():
    if menu_open[0]: sm_win.withdraw(); menu_open[0] = False
    else: sm_win.geometry("260x360+8+42"); sm_win.deiconify(); menu_open[0] = True
win_btn(tb, "  🌀 Activities  ", "#d70a53", "#e01b24", font=("Sans", 10, "bold"), padx=10, pady=4, command=toggle_start).pack(side="left", padx=(6, 4), pady=3)
for tile, name, col, fn in apps:
    win_btn(sm, f"  {name}", "#2e2e2e", "#3a3a3a", fg=col, anchor="w", font=("Sans", 10, "bold"), pady=6, command=lambda f=fn: (toggle_start(), f())).pack(fill="x", pady=2)
    win_btn(tb, name, "#242424", "#353535", fg="#f3f4f6", font=("Sans", 9, "bold"), padx=10, pady=4, command=fn).pack(side="left", padx=2, pady=4)
win_btn(sm, "  Exit ZocoOS", "#a51d24", "#c01c28", anchor="w", font=("Sans", 10, "bold"), pady=6, command=root.destroy).pack(fill="x", pady=(8, 0))
tray = tk.Label(tb, text="", fg="#f3f4f6", bg="#181818", font=("Sans", 10, "bold"), cursor="hand2"); tray.place(relx=0.5, rely=0.5, anchor="center")
tray.bind("<Button-1>", toggle_tray)
win_btn(tb, "Exit UI", "#a51d24", "#c01c28", font=("Sans", 9, "bold"), padx=10, pady=4, command=root.destroy).pack(side="right", padx=8, pady=4)
ram_lbl = tk.Label(tb, text="", fg="#9ca3af", bg="#181818", font=("Sans", 9)); ram_lbl.pack(side="right", padx=10)
def tick():
    m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo") if ":" in l}
    tray.config(text=time.strftime("%a %b %d   %I:%M %p"))
    ram_lbl.config(text=f"RAM {(m['MemTotal']-m['MemAvailable'])//1024}/{m['MemTotal']//1024}MB")
    root.after(1500, tick)
tick(); root.mainloop()'''

code = code.replace(old_tb, new_tb)
code = code.replace('tw.geometry(f"310x215+{W-322}+{H-275}")', 'tw.geometry(f"310x215+{(W-310)//2}+44")')
code = code.replace('MAX_Y = (H - 54) - root.winfo_rooty() - 340', 'MAX_Y = H - root.winfo_rooty() - 340')
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Applied Debian GNOME Top Bar & Adwaita Dark theme!")
