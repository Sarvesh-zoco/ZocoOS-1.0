import re
code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

old_block = re.search(r'note_win = tk\.Toplevel\(root\).*?note_txt\.bind\("<KeyRelease>".*?\)\n', code, re.S).group(0)
crop_note = '''note_card = tk.Frame(desktop, bg="#121212", highlightbackground="#38bdf8", highlightthickness=1)
note_card.place(x=W-604, y=H-418, width=560, height=340)
note_hdr = tk.Label(note_card, text="  :: Zoco Sticky Note", fg="#38bdf8", bg="#18181b", font=("Sans", 9, "bold"), pady=5, cursor="fleur")
note_hdr.pack(fill="x")
note_cv = tk.Canvas(note_card, bg="#121212", highlightthickness=0); note_cv.pack(fill="both", expand=True)
note_bg_id = note_cv.create_image(0, 0, anchor="nw"); note_wp_slice = [None]
note_txt = tk.Text(note_cv, bg="#121212", fg="#f8fafc", insertbackground="#38bdf8", font=("Sans", 10, "bold"), relief="flat", bd=0, highlightthickness=0)
note_cv.create_window(10, 8, window=note_txt, anchor="nw", width=540, height=295)
def sync_note_bg():
    p = open(WP_CFG).read().strip() if os.path.isfile(WP_CFG) else ""
    if p and os.path.isfile(p):
        x, y = note_card.winfo_x()+22, note_card.winfo_y()+50
        sl = Image.open(p).resize((W, H), Image.LANCZOS).crop((max(0,x), max(0,y), min(W,x+560), min(H,y+312))).point(lambda v: int(v*0.55))
        note_wp_slice[0] = ImageTk.PhotoImage(sl); note_cv.itemconfig(note_bg_id, image=note_wp_slice[0])
drag_pos = [0, 0]
note_hdr.bind("<Button-1>", lambda e: drag_pos.__setitem__(0, e.x) or drag_pos.__setitem__(1, e.y))
note_hdr.bind("<B1-Motion>", lambda e: (note_card.place(x=max(0, min(W-604, note_card.winfo_x()+e.x-drag_pos[0])), y=max(0, min(H-418, note_card.winfo_y()+e.y-drag_pos[1]))), sync_note_bg()))
note_f = os.path.expanduser("~/ZocoOS-UI/notes.txt")
if os.path.isfile(note_f): note_txt.insert("1.0", open(note_f).read())
note_txt.bind("<KeyRelease>", lambda e: open(note_f, "w").write(note_txt.get("1.0", "end-1c")))
root.after(200, sync_note_bg)
'''
code = code.replace(old_block, crop_note)
code = code.replace('open(WP_CFG, "w").write(path)', 'open(WP_CFG, "w").write(path); sync_note_bg()')
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Sticky Note now has crisp visible header + live wallpaper slice background!")
