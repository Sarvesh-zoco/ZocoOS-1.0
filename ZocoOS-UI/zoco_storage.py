import tkinter as tk, subprocess

def launch_storage_ui(root, win_btn):
    w = tk.Toplevel(root); w.title("ZocoOS Memory & Storage"); w.geometry("880x520+160+90"); w.configure(bg="#1e1e1e")
    top = tk.Frame(w, bg="#2b2b2b", height=42); top.pack(fill="x")
    hdr = tk.Label(top, text="  💾  Memory & Storage Overview", bg="#383838", fg="#f3f4f6", font=("Sans", 10, "bold"), anchor="w", padx=12, pady=6)
    hdr.pack(side="left", fill="x", expand=True, padx=10, pady=6)
    body = tk.Frame(w, bg="#1e1e1e"); body.pack(fill="both", expand=True)
    side = tk.Frame(body, bg="#262626", width=185); side.pack(fill="y", side="left"); side.pack_propagate(False)
    main = tk.Frame(body, bg="#1e1e1e", padx=18, pady=14); main.pack(fill="both", expand=True, side="left")

    def show_tab(mode):
        for c in main.winfo_children(): c.destroy()
        hdr.config(text=f"  💾  {mode}")
        if mode == "Overview":
            m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo") if ":" in l}
            u_ram, t_ram = (m["MemTotal"]-m["MemAvailable"])//1024, m["MemTotal"]//1024
            for title, val, tot, col in [("System RAM", u_ram, t_ram, "#3584e4"), ("NVMe SSD (/)", 59, 710, "#2ec27e")]:
                card = tk.Frame(main, bg="#262626", padx=14, pady=12); card.pack(fill="x", pady=8)
                tk.Label(card, text=f"{title}:  {val} / {tot} ({int(val/tot*100)}%)", fg="#f3f4f6", bg="#262626", font=("Sans", 10, "bold")).pack(anchor="w")
                bar = tk.Canvas(card, height=14, bg="#141414", highlightthickness=0); bar.pack(fill="x", pady=(6,0))
                bar.create_rectangle(0, 0, int(620*(val/tot)), 14, fill=col, outline="")
            win_btn(main, "  Clean /tmp & Pip Cache  ", "#2563eb", "#3b82f6", pady=7, command=lambda: (subprocess.run("rm -rf ~/.cache/pip/* /tmp/*.py 2>/dev/null", shell=True), show_tab("Overview"))).pack(anchor="w", pady=12)
        else:
            cmd = "free -h" if mode == "Memory & Swap" else ("lsblk -f" if mode == "Partitions" else "du -sh ~/* 2>/dev/null | sort -hr | head -n 10")
            txt = tk.Text(main, bg="#141414", fg="#e5e7eb", font=("Monospace", 10), relief="flat", padx=10, pady=10)
            txt.pack(fill="both", expand=True); txt.insert("1.0", subprocess.getoutput(cmd))

    for tab in ["Overview", "Memory & Swap", "Partitions", "Heavy Folders"]:
        win_btn(side, f"  {tab}", "#262626", "#353535", fg="#e5e7eb", anchor="w", font=("Sans", 10), pady=8, command=lambda t=tab: show_tab(t)).pack(fill="x", padx=6, pady=2)
    show_tab("Overview")
