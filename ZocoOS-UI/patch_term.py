code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()
start = code.index("def open_terminal():")
end = code.index("def open_editor(")
real_term = '''def open_terminal():
    w = tk.Toplevel(root); w.title("sarvam@zocoos: ~"); w.geometry("760x460+160+90"); w.configure(bg="#020617")
    box = tk.Frame(w, bg="#020617"); box.pack(fill="both", expand=True)
    w.update_idletasks()
    subprocess.Popen(["xterm", "-into", str(box.winfo_id()), "-bg", "#020617", "-fg", "#e2e8f0", "-fa", "Monospace", "-fs", "11", "-e", "bash", "-l"])

'''
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code[:start] + real_term + code[end:])
print("Upgraded to real embedded PTY terminal!")
