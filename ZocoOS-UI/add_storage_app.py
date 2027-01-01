import json, os
code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

storage_app = '''def open_storage():
    w = tk.Toplevel(root); w.title("ZocoOS Memory & Storage Manager"); w.geometry("660x460+180+90"); w.configure(bg="#0f172a")
    hdr = tk.Label(w, text="  Memory & Storage Telemetry", fg="#38bdf8", bg="#0f172a", font=("Sans", 12, "bold")); hdr.pack(anchor="w", padx=12, pady=(10, 4))
    info = tk.Text(w, bg="#020617", fg="#e2e8f0", font=("Monospace", 10), relief="flat", height=16); info.pack(fill="both", expand=True, padx=14, pady=6)
    bar = tk.Frame(w, bg="#0f172a"); bar.pack(fill="x", padx=14, pady=(0, 12))
    def refresh():
        if not w.winfo_exists(): return
        mem = subprocess.getoutput("free -h")
        disk = subprocess.getoutput("df -h / /home 2>/dev/null | uniq")
        heavy = subprocess.getoutput("du -sh ~/* 2>/dev/null | sort -hr | head -n 8")
        info.delete("1.0", "end")
        info.insert("1.0", f"=== RAM & SWAP MEMORY ===\\n{mem}\\n\\n=== DISK PARTITIONS ===\\n{disk}\\n\\n=== LARGEST FOLDERS IN HOME ===\\n{heavy}")
    win_btn(bar, "  Refresh Stats  ", "#2563eb", "#3b82f6", pady=6, command=refresh).pack(side="left", padx=4)
    win_btn(bar, "  Clean /tmp & Pip Cache  ", "#059669", "#10b981", pady=6, command=lambda: (subprocess.run("rm -rf ~/.cache/pip/* /tmp/*.py 2>/dev/null", shell=True), refresh())).pack(side="left", padx=4)
    win_btn(bar, "  Inspect Partitions (lsblk)  ", "#334155", "#475569", pady=6, command=lambda: (info.delete("1.0","end"), info.insert("1.0", subprocess.getoutput("lsblk -f")))).pack(side="right", padx=4)
    refresh()

'''
code = code.replace("def open_task_mgr():", storage_app + "def open_task_mgr():")
code = code.replace('"open_task_mgr": open_task_mgr,', '"open_task_mgr": open_task_mgr, "open_storage": open_storage,')
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Added Memory & Storage Manager to zoco_desktop.py!")
