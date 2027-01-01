import re
code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

pattern = r'for i, \(tile, name, col, fn\) in enumerate\(apps\):\n\s+card = tk\.Frame\(desktop[^\n]+\n\s+card\.grid[^\n]+\n\s+win_btn\(card[^\n]+\n'
new_drag = '''for i, (tile, name, col, fn) in enumerate(apps):
    card = tk.Frame(desktop, bg="#131c2e", highlightbackground="#1e293b", highlightthickness=1)
    card.place(x=10, y=10 + i*108)
    b = win_btn(card, tile, "#131c2e", "#1e293b", fg=col, font=("Sans", 11, "bold"), width=12, height=4)
    b.pack()
    st = [0, 0, False]
    b.bind("<ButtonPress-1>", lambda e, s=st: (s.__setitem__(0, e.x), s.__setitem__(1, e.y), s.__setitem__(2, False)))
    b.bind("<B1-Motion>", lambda e, c=card, s=st: (s.__setitem__(2, True), c.place(x=max(0, min(W-150, c.winfo_x()+e.x-s[0])), y=max(0, min(H-180, c.winfo_y()+e.y-s[1])))) if abs(e.x-s[0])+abs(e.y-s[1])>4 else None)
    b.bind("<ButtonRelease-1>", lambda e, f=fn, s=st: f() if not s[2] else None)
'''
code, count = re.subn(pattern, new_drag, code)
assert count == 1, f"Expected 1 match, got {count}"
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("SUCCESS: Desktop icons are now draggable!")
