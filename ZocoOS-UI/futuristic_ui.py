import re
code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

# 1. Replace boxy win_btn with sleek, compact, futuristic pill-bordered button
old_btn = re.search(r'def win_btn\(.*?\n    return b\n', code, re.S).group(0)
new_btn = '''def win_btn(parent, text, bg, hover_bg, fg="#f8fafc", accent="#38bdf8", **kw):
    px, py = kw.pop("padx", 10), kw.pop("pady", 3)
    fnt = kw.pop("font", ("Sans", 9, "bold"))
    wrap = tk.Frame(parent, bg="#2e3440", padx=1, pady=1)
    b = tk.Button(wrap, text=text, bg=bg, fg=fg, activebackground=hover_bg, activeforeground="white",
                  font=fnt, padx=px, pady=py, relief="flat", bd=0, highlightthickness=0, cursor="hand2", **kw)
    b.pack(fill="both", expand=True)
    b.bind("<Enter>", lambda e: (b.config(bg=hover_bg), wrap.config(bg=accent)))
    b.bind("<Leave>", lambda e: (b.config(bg=bg), wrap.config(bg="#2e3440")))
    wrap.bind = b.bind
    return wrap
'''
code = code.replace(old_btn, new_btn)

# 2. Make desktop tiles compact, moderate & futuristic (96x82 px, 115x100 grid)
code = code.replace('GX, GY = 145, 115', 'GX, GY = 115, 100')
code = code.replace('font=("Sans", 11, "bold"), width=12, height=4', 'font=("Sans", 9, "bold"), width=9, height=3, accent=item["color"]')
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Upgraded to compact, futuristic glowing-edge buttons!")
