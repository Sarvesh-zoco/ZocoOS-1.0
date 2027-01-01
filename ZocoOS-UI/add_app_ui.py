code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

add_app_fn = '''
def open_add_app():
    w = tk.Toplevel(root); w.title("Add App to ZocoOS"); w.geometry("400x260+300+180"); w.configure(bg="#0f172a")
    tk.Label(w, text="App Name:", fg="#e2e8f0", bg="#0f172a").pack(anchor="w", padx=20, pady=(14,2))
    n_e = tk.Entry(w, bg="#1e293b", fg="white", relief="flat"); n_e.pack(fill="x", padx=20, ipady=4)
    tk.Label(w, text="Linux Command (e.g. vlc, htop, python3 script.py):", fg="#e2e8f0", bg="#0f172a").pack(anchor="w", padx=20, pady=(10,2))
    c_e = tk.Entry(w, bg="#1e293b", fg="white", relief="flat"); c_e.pack(fill="x", padx=20, ipady=4)
    def create():
        nm, cm = n_e.get().strip(), c_e.get().strip()
        if not nm or not cm: return
        col = len(app_list) // 5; row = len(app_list) % 5
        it = {"name": nm, "icon": f" [+]\\n{nm[:11]}", "color": "#38bdf8", "cmd": cm, "gx": col, "gy": row}
        app_list.append(it); save_apps(); spawn_card(it); w.destroy()
    win_btn(w, "  Add to Desktop Grid  ", "#2563eb", "#3b82f6", pady=7, command=create).pack(pady=18)

ctx.insert_command(0, label="  + Add New App...  ", command=open_add_app)
'''
code = code.replace("tray_open = [False]", add_app_fn + "\ntray_open = [False]")
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Added + Add New App dialog!")
