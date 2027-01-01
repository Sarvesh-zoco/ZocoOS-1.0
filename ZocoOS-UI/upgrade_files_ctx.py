p = "/home/sarvam/ZocoOS-UI/zoco_files.py"
c = open(p).read()

# 1. Remove duplicate "+ Zoco Root" from sidebar
c = c.replace(', ("➕  Zoco Root", os.path.expanduser("~/ZocoOS-Home"))', '')

# 2. Add right-click context menu (New Folder, New File, Rename, Delete) inside Files
ctx_code = '''from tkinter import simpledialog, messagebox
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
'''
c = c.replace('    def render(p, record=True):', ctx_code + '\n    def render(p, record=True):')
c = c.replace('wdg.bind("<Double-Button-1>"', 'wdg.bind("<Button-3>", lambda e, fp=full: (sel_item.__setitem__(0, fp), fctx.tk_popup(e.x_root, e.y_root)))\n                wdg.bind("<Double-Button-1>"')

open(p, "w").write(c)
print("Removed Zoco Root & added right-click New Folder / New File / Delete to Files!")
