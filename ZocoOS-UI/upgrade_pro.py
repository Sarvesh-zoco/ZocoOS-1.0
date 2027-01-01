code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

pro_features = '''
bg_lbl = tk.Label(desktop, bg="#0b1120"); bg_lbl.place(x=0, y=0, relwidth=1, relheight=1); bg_lbl.lower()
wp_ref = [None]
def set_wallpaper():
    p = filedialog.askopenfilename(title="Select PNG/GIF Wallpaper", filetypes=[("Images", "*.png *.gif")])
    if p: wp_ref[0] = tk.PhotoImage(file=p); bg_lbl.config(image=wp_ref[0])

note_card = tk.Frame(desktop, bg="#1e293b", highlightbackground="#38bdf8", highlightthickness=1, padx=8, pady=8)
note_card.place(x=W-310, y=20, width=265, height=195)
tk.Label(note_card, text="  Zoco Sticky Note", fg="#38bdf8", bg="#1e293b", font=("Sans", 10, "bold")).pack(anchor="w")
note_txt = tk.Text(note_card, bg="#0f172a", fg="#f8fafc", insertbackground="white", font=("Sans", 10), relief="flat", height=7)
note_txt.pack(fill="both", expand=True, pady=(4, 0))
note_f = os.path.expanduser("~/ZocoOS-UI/notes.txt")
note_txt.insert("1.0", open(note_f).read() if os.path.isfile(note_f) else "- Build ZocoOS Desktop\\n- Customize Wallpaper\\n")
note_txt.bind("<KeyRelease>", lambda e: open(note_f, "w").write(note_txt.get("1.0", "end-1c")))

ctx.insert_command(0, label="  Set Image Wallpaper...  ", command=set_wallpaper)
'''
code = code.replace("tray_open = [False]", pro_features + "\ntray_open = [False]")
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Added Wallpaper Loader & Auto-Saving Sticky Notes!")
