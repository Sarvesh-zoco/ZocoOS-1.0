code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

note_block = '''root.update()
MAX_Y = H - root.winfo_rooty() - 340
note_card = tk.Frame(root, bg="#181818", highlightbackground="#38bdf8", highlightthickness=1, padx=8, pady=8)
note_card.place(x=W-560, y=MAX_Y, width=560, height=340)
note_hdr = tk.Label(note_card, text="  :: Zoco Sticky Note", fg="#38bdf8", bg="#181818", font=("Sans", 9, "bold"), cursor="fleur")
note_hdr.pack(fill="x")
drag_pos = [0, 0]
note_hdr.bind("<Button-1>", lambda e: drag_pos.__setitem__(0, e.x) or drag_pos.__setitem__(1, e.y))
note_hdr.bind("<B1-Motion>", lambda e: note_card.place(x=max(0, min(W-560, note_card.winfo_x()+e.x-drag_pos[0])), y=max(0, min(MAX_Y, note_card.winfo_y()+e.y-drag_pos[1]))))
note_txt = tk.Text(note_card, bg="#121212", fg="#f8fafc", insertbackground="#38bdf8", font=("Sans", 10), relief="flat")
note_txt.pack(fill="both", expand=True, pady=(4, 0))
note_f = os.path.expanduser("~/ZocoOS-UI/notes.txt")
if os.path.isfile(note_f): note_txt.insert("1.0", open(note_f).read())
note_txt.bind("<KeyRelease>", lambda e: open(note_f, "w").write(note_txt.get("1.0", "end-1c")))
tray_open = [False]'''

code = code.replace("tray_open = [False]", note_block)
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Restored futuristic Sticky Note in bottom-right!")
