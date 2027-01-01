code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

tray_controls = '''
vol_row = tk.Frame(tf, bg="#0f172a"); vol_row.pack(fill="x", pady=(6, 0))
win_btn(vol_row, "Vol -", "#1e293b", "#334155", padx=8, pady=4, command=lambda: subprocess.Popen("pactl set-sink-volume @DEFAULT_SINK@ -10%", shell=True)).pack(side="left", padx=2)
win_btn(vol_row, "Mute", "#1e293b", "#334155", padx=8, pady=4, command=lambda: subprocess.Popen("pactl set-sink-mute @DEFAULT_SINK@ toggle", shell=True)).pack(side="left", padx=2)
win_btn(vol_row, "Vol +", "#1e293b", "#334155", padx=8, pady=4, command=lambda: subprocess.Popen("pactl set-sink-volume @DEFAULT_SINK@ +10%", shell=True)).pack(side="left", padx=2)
win_btn(vol_row, "Wi-Fi", "#2563eb", "#3b82f6", padx=8, pady=4, command=lambda: subprocess.Popen("nm-connection-editor || gnome-control-center wifi", shell=True)).pack(side="right", padx=2)
'''
code = code.replace("def toggle_tray(e=None):", tray_controls + "\ndef toggle_tray(e=None):")
code = code.replace('tw.geometry(f"300x165+{W-312}+{H-225}")', 'tw.geometry(f"310x215+{W-322}+{H-275}")')

open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Added Volume & Wi-Fi Tray Controls!")
