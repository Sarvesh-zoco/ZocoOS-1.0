code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

tray_block = '''tray_open = [False]
tw = tk.Toplevel(root); tw.overrideredirect(True); tw.attributes("-topmost", True); tw.withdraw()
tf = tk.Frame(tw, bg="#242424", highlightbackground="#3584e4", highlightthickness=1, padx=12, pady=12); tf.pack(fill="both", expand=True)
tk.Label(tf, text=time.strftime("%A, %d %B %Y"), fg="#62a0ea", bg="#242424", font=("Sans", 11, "bold")).pack(pady=(0, 8))
calc_e = tk.Entry(tf, bg="#181818", fg="white", insertbackground="white", font=("Monospace", 11), relief="flat"); calc_e.pack(fill="x", ipady=5)
calc_e.insert(0, "25 * 48")
calc_res = tk.Label(tf, text="= 1200  (Press Enter)", fg="#4ade80", bg="#242424", font=("Monospace", 10)); calc_res.pack(pady=6)
calc_e.bind("<Return>", lambda e: calc_res.config(text=f"= {eval(calc_e.get(), {'__builtins__': None}, {})}"))
vol_row = tk.Frame(tf, bg="#242424"); vol_row.pack(fill="x", pady=(6, 0))
for lbl, cmd in [("Vol -", "pactl set-sink-volume @DEFAULT_SINK@ -10%"), ("Mute", "pactl set-sink-mute @DEFAULT_SINK@ toggle"), ("Vol +", "pactl set-sink-volume @DEFAULT_SINK@ +10%")]:
    win_btn(vol_row, lbl, "#353535", "#4a4a4a", padx=8, pady=4, command=lambda c=cmd: subprocess.Popen(c, shell=True)).pack(side="left", padx=2)
def toggle_tray(e=None):
    if tray_open[0]: tw.withdraw(); tray_open[0] = False
    else: tw.geometry(f"310x215+{(W-310)//2}+44"); tw.deiconify(); tray_open[0] = True
tray = tk.Label('''

code = code.replace("tray = tk.Label(", tray_block)
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Restored toggle_tray cleanly!")
