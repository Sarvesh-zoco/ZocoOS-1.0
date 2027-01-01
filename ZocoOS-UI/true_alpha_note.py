import re
code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

old_block = re.search(r'note_card = tk\.Frame\(desktop.*?root\.after\(200, sync_note_bg\)\n', code, re.S).group(0)
alpha_note = '''note_win = tk.Toplevel(root); note_win.transient(root); note_win.overrideredirect(True)
note_win.geometry(f"560x340+{W-570}+{H-350}")
note_win.update_idletasks(); note_win.attributes("-alpha", 0.72)
note_card = tk.Frame(note_win, bg="#121212", highlightbackground="#38bdf8", highlightthickness=1, padx=8, pady=8)
note_card.pack(fill="both", expand=True)
note_hdr = tk.Label(note_card, text="  :: Zoco Sticky Note", fg="#38bdf8", bg="#18181b", font=("Sans", 9, "bold"), pady=4, cursor="fleur")
note_hdr.pack(fill="x")
drag_pos = [0, 0]
note_hdr.bind("<Button-1>", lambda e: drag_pos.__setitem__(0, e.x) or drag_pos.__setitem__(1, e.y))
note_hdr.bind("<B1-Motion>", lambda e: note_win.geometry(f"560x340+{max(0, min(W-560, note_win.winfo_x()+e.x-drag_pos[0]))}+{max(34, min(H-340, note_win.winfo_y()+e.y-drag_pos[1]))}"))
note_txt = tk.Text(note_card, bg="#121212", fg="#f8fafc", insertbackground="#38bdf8", font=("Sans", 10, "bold"), relief="flat")
note_txt.pack(fill="both", expand=True, pady=(4, 0))
note_f = os.path.expanduser("~/ZocoOS-UI/notes.txt")
if os.path.isfile(note_f): note_txt.insert("1.0", open(note_f).read())
note_txt.bind("<KeyRelease>", lambda e: open(note_f, "w").write(note_txt.get("1.0", "end-1c")))
'''
code = code.replace(old_block, alpha_note).replace("; sync_note_bg()", "")
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Enabled true compositor alpha transparency (0.72) with transient(root)!")
