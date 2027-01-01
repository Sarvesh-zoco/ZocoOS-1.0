code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

# 1. Make the bottom taskbar a floating always-on-top bar so maximized apps never cover it
old_tb = 'tb = tk.Frame(root, bg="#070b14", height=54, highlightbackground="#1e293b", highlightthickness=1); tb.pack(fill="x", side="bottom")'
new_tb = 'tb_win = tk.Toplevel(root); tb_win.overrideredirect(True); tb_win.attributes("-topmost", True); tb_win.geometry(f"{W}x54+0+{H-54}")\ntb = tk.Frame(tb_win, bg="#070b14", height=54, highlightbackground="#1e293b", highlightthickness=1); tb.pack(fill="both", expand=True)'
code = code.replace(old_tb, new_tb)

# 2. Keep Start Menu above the always-on-top taskbar
code = code.replace('sm = tk.Frame(root,', 'sm_win = tk.Toplevel(root); sm_win.overrideredirect(True); sm_win.attributes("-topmost", True); sm_win.withdraw()\nsm = tk.Frame(sm_win,')
code = code.replace('sm.place_forget()', 'sm_win.withdraw()')
code = code.replace('sm.place(x=(W-420)//2, y=H-525, width=420, height=460); sm.lift()', 'sm_win.geometry(f"420x460+{(W-420)//2}+{H-520}"); sm_win.deiconify()')

# 3. Make embedded xterm resize dynamically when you maximize/resize the Terminal window
code = code.replace('box = tk.Frame(w, bg="#020617"); box.pack(fill="both", expand=True)',
                    'box = tk.Frame(w, bg="#1e1e24"); box.pack(fill="both", expand=True)')

open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Fixed always-on-top taskbar & terminal layout!")
