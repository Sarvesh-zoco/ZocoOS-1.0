code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()
missing = '''def open_editor(filepath=None):
    w = tk.Toplevel(root); w.title(f"Code Studio - {filepath or 'untitled.py'}"); w.geometry("640x440+190+100"); w.configure(bg="#0f172a")
    cur_f = [filepath]; bar = tk.Frame(w, bg="#1e293b"); bar.pack(fill="x", padx=6, pady=4)
    ed = tk.Text(w, bg="#020617", fg="#e2e8f0", insertbackground="white", font=("Monospace", 10), relief="flat"); ed.pack(fill="both", expand=True, padx=8, pady=(0, 8))
    ed.insert("1.0", open(filepath, errors="ignore").read() if filepath and os.path.isfile(filepath) else "# ZocoOS Python Script\\nprint('Hello ZocoOS!')\\n")
    def save_f():
        f = cur_f[0] or filedialog.asksaveasfilename(initialdir=os.path.expanduser("~"))
        if f: cur_f[0] = f; open(f, "w").write(ed.get("1.0", "end-1c")); w.title(f"Code Studio - {f}")
    win_btn(bar, "  Save  ", "#059669", "#10b981", command=save_f).pack(side="left", padx=4, pady=3)
    win_btn(bar, "  Run Python  ", "#2563eb", "#3b82f6", command=lambda: (open("/tmp/run.py","w").write(ed.get("1.0","end")), subprocess.Popen("python3 /tmp/run.py", shell=True))).pack(side="left", padx=4, pady=3)

def open_files(path=os.path.expanduser("~")):
    w = tk.Toplevel(root); w.title("File Explorer"); w.geometry("600x420+210+110"); w.configure(bg="#0f172a")
    nav = tk.Frame(w, bg="#1e293b"); nav.pack(fill="x", padx=8, pady=6)
    lb = tk.Listbox(w, bg="#020617", fg="#e2e8f0", font=("Monospace", 10), relief="flat", selectbackground="#2563eb"); lb.pack(fill="both", expand=True, padx=8, pady=(0, 8))
    cur = [path]
    def load(p):
        cur[0] = p; lb.delete(0, "end"); lb.insert("end", "..")
        for f in sorted(os.listdir(p)): lb.insert("end", f + ("/" if os.path.isdir(os.path.join(p, f)) else ""))
    for p in ["/", os.path.expanduser("~"), os.path.expanduser("~/ZocoOS-UI"), "/tmp"]:
        win_btn(nav, os.path.basename(p) or "/", "#334155", "#475569", padx=10, pady=3, command=lambda x=p: load(x)).pack(side="left", padx=3, pady=3)
    lb.bind("<Double-Button-1>", lambda e: (lambda s: load(os.path.dirname(cur[0]) if s==".." else os.path.join(cur[0], s.rstrip("/"))) if os.path.isdir(os.path.dirname(cur[0]) if s==".." else os.path.join(cur[0], s.rstrip("/"))) else open_editor(os.path.join(cur[0], s)))(lb.get(lb.curselection())) if lb.curselection() else None); load(path)

'''
code = code.replace("def open_settings():", missing + "def open_settings():")
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
