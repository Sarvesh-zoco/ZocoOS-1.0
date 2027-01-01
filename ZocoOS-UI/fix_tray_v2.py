p = "/home/sarvam/ZocoOS-UI/zoco_desktop.py"
c = open(p).read()

tray_code = '''tray_open = [False]; tw = tk.Toplevel(root); tw.overrideredirect(True); tw.attributes("-topmost", True); tw.withdraw()
tf = tk.Frame(tw, bg="#18181b", highlightbackground="#38bdf8", highlightthickness=1, padx=12, pady=12); tf.pack(fill="both", expand=True)
tk.Label(tf, text=time.strftime("%A, %d %B %Y"), fg="#38bdf8", bg="#18181b", font=("Sans", 10, "bold")).pack(pady=(0, 6))
ce = tk.Entry(tf, bg="#121212", fg="white", insertbackground="white", font=("Monospace", 10), relief="flat"); ce.pack(fill="x", ipady=4); ce.insert(0, "25 * 48")
cr = tk.Label(tf, text="= 1200  (Enter)", fg="#4ade80", bg="#18181b", font=("Monospace", 9)); cr.pack(pady=4)
ce.bind("<Return>", lambda e: cr.config(text=f"= {eval(ce.get(), {'__builtins__': None}, {})}"))
def toggle_tray(e=None):
    if tray_open[0]: tw.withdraw(); tray_open[0] = False
    else: py = tb_win.winfo_y() + 40 if tb_win.winfo_y() < H//2 else tb_win.winfo_y() - 155; tw.geometry(f"290x150+{(W-290)//2}+{py}"); tw.deiconify(); tray_open[0] = True
tray.bind("<Button-1>", toggle_tray)'''

c = c.replace('tray.bind("<Button-1>", toggle_tray)', tray_code)
open(p, "w").write(c)
print("Fixed toggle_tray cleanly!")
