import re
code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

old_tb = re.search(r'tb_win = tk\.Toplevel\(root\).*?tick\(\); root\.mainloop\(\)', code, re.S).group(0)
new_tb = '''tb_win = tk.Toplevel(root); tb_win.overrideredirect(True); tb_win.attributes("-topmost", True); tb_win.geometry(f"{W}x36+0+0")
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
'''
code = code.replace(old_tb, new_tb + "\n# __TAIL__")
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Part 1 applied!")
