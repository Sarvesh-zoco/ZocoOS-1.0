code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

extras = '''
ctx = tk.Menu(root, tearoff=0, bg="#0f172a", fg="#f8fafc", activebackground="#2563eb", activeforeground="white", bd=0)
ctx.add_command(label="  New Python File  ", command=lambda: open_editor())
ctx.add_command(label="  New Folder  ", command=lambda: (os.makedirs(os.path.expanduser(f"~/Folder_{int(time.time())}"), exist_ok=True), open_files()))
ctx.add_command(label="  Open Terminal  ", command=open_terminal)
ctx.add_separator()
ctx.add_command(label="  Theme: Sapphire  ", command=lambda: (root.configure(bg="#0c192c"), desktop.configure(bg="#0c192c")))
ctx.add_command(label="  Theme: Obsidian  ", command=lambda: (root.configure(bg="#09090b"), desktop.configure(bg="#09090b")))
desktop.bind("<Button-3>", lambda e: ctx.tk_popup(e.x_root, e.y_root))

tray_open = [False]
tw = tk.Toplevel(root); tw.overrideredirect(True); tw.attributes("-topmost", True); tw.withdraw()
tf = tk.Frame(tw, bg="#0f172a", highlightbackground="#38bdf8", highlightthickness=1, padx=12, pady=12); tf.pack(fill="both", expand=True)
tk.Label(tf, text=time.strftime("%A, %d %B %Y"), fg="#38bdf8", bg="#0f172a", font=("Sans", 11, "bold")).pack(pady=(0, 8))
calc_e = tk.Entry(tf, bg="#1e293b", fg="white", insertbackground="white", font=("Monospace", 11), relief="flat"); calc_e.pack(fill="x", ipady=5)
calc_e.insert(0, "25 * 48")
calc_res = tk.Label(tf, text="= 1200  (Press Enter)", fg="#4ade80", bg="#0f172a", font=("Monospace", 10)); calc_res.pack(pady=6)
calc_e.bind("<Return>", lambda e: calc_res.config(text=f"= {eval(calc_e.get(), {'__builtins__': None}, {})}"))
def toggle_tray(e=None):
    if tray_open[0]: tw.withdraw(); tray_open[0] = False
    else: tw.geometry(f"300x165+{W-312}+{H-225}"); tw.deiconify(); tray_open[0] = True
tray.configure(cursor="hand2"); tray.bind("<Button-1>", toggle_tray)
'''
code = code.replace("tick(); root.mainloop()", extras + "\ntick(); root.mainloop()")
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Added Right-Click Desktop Menu & Tray Calculator!")
