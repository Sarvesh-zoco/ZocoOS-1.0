code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

# Clean up any leftover note lines first
lines = [l for l in code.splitlines() if not any(k in l for k in ["note_card", "note_txt", "note_f", "note_hdr", "Zoco Sticky Note"])]
code = "\n".join(lines)

movable_note = '''
note_card = tk.Frame(desktop, bg="#1e293b", highlightbackground="#38bdf8", highlightthickness=1, padx=8, pady=8)
note_card.place(x=W-310, y=20, width=265, height=195)
note_hdr = tk.Label(note_card, text="  :: Zoco Sticky Note", fg="#38bdf8", bg="#1e293b", font=("Sans", 10, "bold"), cursor="fleur")
note_hdr.pack(fill="x")
drag_pos = [0, 0]
note_hdr.bind("<Button-1>", lambda e: drag_pos.__setitem__(0, e.x) or drag_pos.__setitem__(1, e.y))
note_hdr.bind("<B1-Motion>", lambda e: note_card.place(x=note_card.winfo_x()+e.x-drag_pos[0], y=note_card.winfo_y()+e.y-drag_pos[1]))
note_txt = tk.Text(note_card, bg="#0f172a", fg="#f8fafc", insertbackground="white", font=("Sans", 10), relief="flat", height=7)
note_txt.pack(fill="both", expand=True, pady=(4, 0))
note_f = os.path.expanduser("~/ZocoOS-UI/notes.txt")
if os.path.isfile(note_f): note_txt.insert("1.0", open(note_f).read())
note_txt.bind("<KeyRelease>", lambda e: open(note_f, "w").write(note_txt.get("1.0", "end-1c")))
'''
code = code.replace("tray_open = [False]", movable_note + "\ntray_open = [False]")
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
rm_old = os.path.expanduser("~/ZocoOS-UI/notes.txt")
if os.path.isfile(rm_old): os.remove(rm_old)
print("Added blank, movable Sticky Note!")
