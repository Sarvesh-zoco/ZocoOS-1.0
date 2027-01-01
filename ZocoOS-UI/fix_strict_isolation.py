p = "/home/sarvam/ZocoOS-UI/zoco_files.py"
c = open(p).read()

# Point ALL sidebar folders strictly inside ~/ZocoOS-Home
for sub in ["Desktop", "Documents", "Downloads", "Music", "Pictures", "Videos"]:
    c = c.replace(f'os.path.expanduser("~/{sub}")', f'os.path.expanduser("~/ZocoOS-Home/{sub}")')
c = c.replace('("⚙  ZocoOS-UI", os.path.expanduser("~/ZocoOS-UI"))', '("⚙  Projects", os.path.expanduser("~/ZocoOS-Home/Projects"))')

# Hard-block any directory outside ~/ZocoOS-Home from rendering
c = c.replace('if not os.path.isdir(p): return', 'if not os.path.isdir(p) or not os.path.abspath(p).startswith(os.path.expanduser("~/ZocoOS-Home")): return')

open(p, "w").write(c)
print("Strict isolation enforced across all sidebar places & navigation!")
