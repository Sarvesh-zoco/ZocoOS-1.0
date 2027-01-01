import tkinter as tk
from tkinter import simpledialog
import subprocess, os

def launch_ios_settings(root, win_btn, apply_wp, start_tab="Wi-Fi"):
    w = tk.Toplevel(root); w.title("ZocoOS Settings"); w.geometry("860x540+180+90"); w.configure(bg="#0d0f14")
    body = tk.Frame(w, bg="#0d0f14"); body.pack(fill="both", expand=True)
    side = tk.Frame(body, bg="#13161f", width=210); side.pack(fill="y", side="left"); side.pack_propagate(False)
    tk.Label(side, text="  Settings", fg="#f8fafc", bg="#13161f", font=("Sans", 15, "bold")).pack(anchor="w", padx=12, pady=(18, 14))
    main = tk.Frame(body, bg="#0d0f14", padx=22, pady=18); main.pack(fill="both", expand=True, side="left")

    def toggle_pill(parent, label, state_cmd, on_cmd, off_cmd):
        row = tk.Frame(parent, bg="#161a24", padx=16, pady=12); row.pack(fill="x", pady=6)
        tk.Label(row, text=label, fg="#f1f5f9", bg="#161a24", font=("Sans", 11, "bold")).pack(side="left")
        is_on = ["enabled" in subprocess.getoutput(state_cmd).lower()]
        btn = tk.Button(row, text="  ON  " if is_on[0] else "  OFF  ", bg="#10b981" if is_on[0] else "#334155",
                        fg="white", font=("Sans", 9, "bold"), relief="flat", cursor="hand2", padx=10, pady=4)
        def flip():
            is_on[0] = not is_on[0]; subprocess.Popen(on_cmd if is_on[0] else off_cmd, shell=True)
            btn.config(text="  ON  " if is_on[0] else "  OFF  ", bg="#10b981" if is_on[0] else "#334155")
        btn.config(command=flip); btn.pack(side="right")
    def show_tab(tab):
        for c in main.winfo_children(): c.destroy()
        tk.Label(main, text=tab, fg="#38bdf8", bg="#0d0f14", font=("Sans", 16, "bold")).pack(anchor="w", pady=(0, 12))
        if tab == "Wi-Fi":
            toggle_pill(main, "Wi-Fi Radio", "nmcli radio wifi", "nmcli radio wifi on", "nmcli radio wifi off")
            box = tk.Frame(main, bg="#161a24", padx=14, pady=10); box.pack(fill="both", expand=True, pady=8)
            nets = [l.split(":") for l in subprocess.getoutput("nmcli -t -f ACTIVE,SSID,SIGNAL dev wifi list").splitlines() if ":" in l]
            for act, ssid, sig in nets[:8]:
                if not ssid: continue
                r = tk.Frame(box, bg="#1e2330", padx=12, pady=8); r.pack(fill="x", pady=3)
                tk.Label(r, text=f"{'✔ ' if act=='yes' else '   '}{ssid}   ({sig}%)", fg="#34d399" if act=="yes" else "#e2e8f0", bg="#1e2330", font=("Sans", 10, "bold")).pack(side="left")
                win_btn(r, "Connect", "#2563eb", "#3b82f6", padx=10, pady=2, command=lambda s=ssid: subprocess.Popen(f"nmcli dev wifi connect '{s}' || nmcli dev wifi connect '{s}' password '{simpledialog.askstring('Wi-Fi', f'Password for {s}:', show='*', parent=w)}'", shell=True)).pack(side="right")
        elif tab == "Bluetooth":
            toggle_pill(main, "Bluetooth Power", "bluetoothctl show | grep Powered", "bluetoothctl power on", "bluetoothctl power off")
            txt = tk.Text(main, bg="#161a24", fg="#e2e8f0", font=("Monospace", 10), relief="flat", padx=12, pady=12); txt.pack(fill="both", expand=True, pady=8)
            txt.insert("1.0", subprocess.getoutput("bluetoothctl devices"))
        elif tab == "Sound & Display":
            for lbl, cmd in [("Volume -10%", "pactl set-sink-volume @DEFAULT_SINK@ -10%"), ("Mute / Unmute", "pactl set-sink-mute @DEFAULT_SINK@ toggle"), ("Volume +10%", "pactl set-sink-volume @DEFAULT_SINK@ +10%")]:
                win_btn(main, f"  {lbl}  ", "#161a24", "#2563eb", pady=8, command=lambda c=cmd: subprocess.Popen(c, shell=True)).pack(fill="x", pady=5)
        elif tab == "About ZocoOS":
            card = tk.Frame(main, bg="#161a24", padx=18, pady=16); card.pack(fill="x")
            tk.Label(card, text="ZocoOS GNU/Linux 1.0  •  Futuristic Edition\nKernel: Linux 6.12  |  RAM: 32 GB  |  NVMe: 710 GB", fg="#e2e8f0", bg="#161a24", font=("Sans", 11), justify="left").pack(anchor="w")

    for t, ico in [("Wi-Fi", "📶"), ("Bluetooth", "ᛒ"), ("Sound & Display", "🔊"), ("About ZocoOS", "⚡")]:
        win_btn(side, f"  {ico}  {t}", "#13161f", "#1e2330", fg="#e2e8f0", anchor="w", font=("Sans", 10, "bold"), pady=8, command=lambda x=t: show_tab(x)).pack(fill="x", padx=10, pady=3)
    show_tab(start_tab)
