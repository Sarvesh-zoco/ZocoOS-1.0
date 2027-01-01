import re
code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

old_block = re.search(r'note_card = tk\.Frame\(desktop.*?root\.after\(200, sync_note_bg\)\n', code, re.S).group(0)
canvas_note = '''note_card = tk.Frame(desktop, bg="#121212", highlightbackground="#38bdf8", highlightthickness=1)
note_card.place(x=W-604, y=H-418, width=560, height=340)
note_hdr = tk.Label(note_card, text="  :: Zoco Sticky Note", fg="#38bdf8", bg="#18181b", font=("Sans", 9, "bold"), pady=5, cursor="fleur")
note_hdr.pack(fill="x")
note_cv = tk.Canvas(note_card, bg="#121212", highlightthickness=0, cursor="xterm"); note_cv.pack(fill="both", expand=True)
note_bg_id = note_cv.create_image(0, 0, anchor="nw"); note_wp_slice = [None]
note_f = os.path.expanduser("~/ZocoOS-UI/notes.txt")
note_str = [open(note_f).read() if os.path.isfile(note_f) else ""]
note_tid = note_cv.create_text(14, 12, text=note_str[0] + "|", fill="#f8fafc", font=("Sans", 11, "bold"), anchor="nw", width=530)
def sync_note_bg():
    p = open(WP_CFG).read().strip() if os.path.isfile(WP_CFG) else ""
    if p and os.path.isfile(p):
        x, y = note_card.winfo_x()+22, note_card.winfo_y()+50
        sl = Image.open(p).resize((W, H), Image.LANCZOS).crop((max(0,x), max(0,y), min(W,x+560), min(H,y+312))).point(lambda v: int(v*0.65))
        note_wp_slice[0] = ImageTk.PhotoImage(sl); note_cv.itemconfig(note_bg_id, image=note_wp_slice[0])
def on_key(e):
    if e.keysym == "BackSpace": note_str[0] = note_str[0][:-1]
    elif e.keysym == "Return": note_str[0] += "\n"
    elif e.char and e.char.isprintable(): note_str[0] += e.char
    note_cv.itemconfig(note_tid, text=note_str[0] + "|"); open(note_f, "w").write(note_str[0])
note_cv.bind("<Button-1>", lambda e: note_cv.focus_set()); note_cv.bind("<Key>", on_key)
drag_pos = [0, 0]
note_hdr.bind("<Button-1>", lambda e: drag_pos.__setitem__(0, e.x) or drag_pos.__setitem__(1, e.y))
note_hdr.bind("<B1-Motion>", lambda e: (note_card.place(x=max(0, min(W-604, note_card.winfo_x()+e.x-drag_pos[0])), y=max(0, min(H-418, note_card.winfo_y()+e.y-drag_pos[1]))), sync_note_bg()))
root.after(200, sync_note_bg)
'''
code = code.replace(old_block, canvas_note)
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Replaced opaque tk.Text with pure transparent Canvas text!")
