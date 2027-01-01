import tkinter as tk, os, subprocess

def launch_nautilus_tk(root, win_btn, open_editor, start_path=os.path.expanduser("~/ZocoOS-Home")):
    w = tk.Toplevel(root); w.title("Files"); w.geometry("920x560+140+80"); w.configure(bg="#1e1e1e")
    hist, idx, cur = [start_path], [0], [start_path]

    top = tk.Frame(w, bg="#2b2b2b", height=44); top.pack(fill="x")
    path_lbl = tk.Label(top, text="  🏠  Home", bg="#383838", fg="#f3f4f6", font=("Sans", 10, "bold"), anchor="w", padx=12, pady=6)
    
    body = tk.Frame(w, bg="#1e1e1e"); body.pack(fill="both", expand=True)
    side = tk.Frame(body, bg="#262626", width=185); side.pack(fill="y", side="left"); side.pack_propagate(False)
    main = tk.Canvas(body, bg="#1e1e1e", highlightthickness=0); main.pack(fill="both", expand=True, side="left")
    grid = tk.Frame(main, bg="#1e1e1e"); main.create_window((0, 0), window=grid, anchor="nw")
    grid.bind("<Configure>", lambda e: main.configure(scrollregion=main.bbox("all")))
    main.bind_all("<MouseWheel>", lambda e: main.yview_scroll(-1*(e.delta//120), "units"))
    main.bind_all("<Button-4>", lambda e: main.yview_scroll(-1, "units"))
    main.bind_all("<Button-5>", lambda e: main.yview_scroll(1, "units"))
    from tkinter import simpledialog, messagebox
    fctx = tk.Menu(w, tearoff=0, bg="#262626", fg="#f3f4f6", activebackground="#3584e4", bd=0)
    sel_item = [None]
    def new_dir():
        n = simpledialog.askstring("New Folder", "Folder name:", parent=w)
        if n: os.makedirs(os.path.join(cur[0], n), exist_ok=True); render(cur[0], False)
    def new_file():
        n = simpledialog.askstring("New File", "File name (e.g. app.py):", parent=w)
        if n: open(os.path.join(cur[0], n), "w").close(); render(cur[0], False)
    def del_item():
        if sel_item[0] and messagebox.askyesno("Delete", f"Delete {os.path.basename(sel_item[0])}?", parent=w):
            subprocess.run(["rm", "-rf", sel_item[0]]); render(cur[0], False)
    fctx.add_command(label="  New Folder  ", command=new_dir)
    fctx.add_command(label="  New File  ", command=new_file)
    fctx.add_command(label="  Delete Selected  ", command=del_item)
    main.bind("<Button-3>", lambda e: (sel_item.__setitem__(0, None), fctx.tk_popup(e.x_root, e.y_root)))

    def render(p, record=True):
        if not os.path.isdir(p) or not os.path.abspath(p).startswith(os.path.expanduser("~/ZocoOS-Home")): return
        cur[0] = p
        if record and (not hist or hist[idx[0]] != p):
            del hist[idx[0]+1:]; hist.append(p); idx[0] = len(hist)-1
        home = os.path.expanduser("~/ZocoOS-Home")
        disp = "🏠  Home" if p == home else f"📁  {p.replace(home, 'Home')}"
        path_lbl.config(text=f"  {disp}")
        for child in grid.winfo_children(): child.destroy()
        items = sorted([f for f in os.listdir(p) if not f.startswith(".")], key=lambda x: (not os.path.isdir(os.path.join(p, x)), x.lower()))
        cols = 7
        for i, name in enumerate(items):
            full = os.path.join(p, name); is_d = os.path.isdir(full)
            tile = tk.Frame(grid, bg="#1e1e1e", padx=10, pady=10); tile.grid(row=i//cols, column=i%cols, sticky="n")
            ico = tk.Canvas(tile, width=64, height=52, bg="#1e1e1e", highlightthickness=0, cursor="hand2"); ico.pack()
            if is_d:
                ico.create_rectangle(6, 10, 28, 18, fill="#3584e4", outline=""); ico.create_rectangle(6, 15, 58, 46, fill="#62a0ea", outline="")
            else:
                ico.create_rectangle(14, 6, 50, 46, fill="#e5e7eb", outline=""); ico.create_polygon(38, 6, 50, 18, 38, 18, fill="#9ca3af")
            lbl = tk.Label(tile, text=name[:13] + ("\n"+name[13:24] if len(name)>13 else ""), bg="#1e1e1e", fg="#e5e7eb", font=("Sans", 9), justify="center", cursor="hand2"); lbl.pack(pady=(4, 0))
            for wdg in (tile, ico, lbl):
                wdg.bind("<Enter>", lambda e, t=tile, l=lbl, c=ico: (t.config(bg="#2d2d2d"), l.config(bg="#2d2d2d"), c.config(bg="#2d2d2d")))
                wdg.bind("<Leave>", lambda e, t=tile, l=lbl, c=ico: (t.config(bg="#1e1e1e"), l.config(bg="#1e1e1e"), c.config(bg="#1e1e1e")))
                wdg.bind("<Button-3>", lambda e, fp=full: (sel_item.__setitem__(0, fp), fctx.tk_popup(e.x_root, e.y_root)))
                wdg.bind("<Double-Button-1>", lambda e, fp=full, d=is_d: render(fp) if d else open_editor(fp))

    win_btn(top, " < ", "#2b2b2b", "#3d3d3d", padx=8, pady=5, command=lambda: (idx.__setitem__(0, max(0, idx[0]-1)), render(hist[idx[0]], False))).pack(side="left", padx=(8, 2), pady=6)
    win_btn(top, " > ", "#2b2b2b", "#3d3d3d", padx=8, pady=5, command=lambda: (idx.__setitem__(0, min(len(hist)-1, idx[0]+1)), render(hist[idx[0]], False))).pack(side="left", padx=(0, 8), pady=6)
    path_lbl.pack(side="left", fill="x", expand=True, padx=(0, 12), pady=6)

    places = [("🏠  Zoco Home", os.path.expanduser("~/ZocoOS-Home")), ("🖥  Desktop", os.path.expanduser("~/ZocoOS-Home/Desktop")), ("📄  Documents", os.path.expanduser("~/ZocoOS-Home/Documents")), ("⬇  Downloads", os.path.expanduser("~/ZocoOS-Home/Downloads")), ("🎵  Music", os.path.expanduser("~/ZocoOS-Home/Music")), ("🖼  Pictures", os.path.expanduser("~/ZocoOS-Home/Pictures")), ("🎬  Videos", os.path.expanduser("~/ZocoOS-Home/Videos")), ("⚙  Projects", os.path.expanduser("~/ZocoOS-Home/Projects"))]
    for label, target in places:
        win_btn(side, f"  {label}", "#262626", "#353535", fg="#e5e7eb", anchor="w", font=("Sans", 10), pady=7, command=lambda t=target: render(t if os.path.isdir(t) else os.path.expanduser("~/ZocoOS-Home"))).pack(fill="x", padx=6, pady=2)
    render(start_path)
