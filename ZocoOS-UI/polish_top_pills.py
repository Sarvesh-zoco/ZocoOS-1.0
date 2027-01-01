code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

code = code.replace('height=38', 'height=34').replace('W}x38+0+0', 'W}x34+0+0')
code = code.replace('win_btn(tb, "  🌀 Activities  ", "#d70a53", "#e01b24", font=("Sans", 10, "bold"), padx=10, pady=4',
                    'win_btn(tb, " 🌀 Activities ", "#1f121e", "#d70a53", fg="#ff4d8d", accent="#d70a53", font=("Sans", 9, "bold"), padx=8, pady=2')
code = code.replace('win_btn(tb, name, "#242424", "#353535", fg="#f3f4f6", font=("Sans", 9, "bold"), padx=10, pady=4',
                    'win_btn(tb, name, "#1a1f2c", "#252d3d", fg="#e2e8f0", accent=col, font=("Sans", 8, "bold"), padx=8, pady=2')
code = code.replace('win_btn(tb, "Exit UI", "#a51d24", "#c01c28", font=("Sans", 9, "bold"), padx=10, pady=4',
                    'win_btn(tb, "Exit", "#2a1218", "#c01c28", fg="#fca5a5", accent="#ef4444", font=("Sans", 8, "bold"), padx=8, pady=2')

open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Polished futuristic top panel pills!")
