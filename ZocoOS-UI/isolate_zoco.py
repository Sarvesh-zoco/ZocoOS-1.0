for fn in ["zoco_desktop.py", "zoco_files.py"]:
    p = f"/home/sarvam/ZocoOS-UI/{fn}"
    c = open(p).read()
    c = c.replace('os.path.expanduser("~")', 'os.path.expanduser("~/ZocoOS-Home")')
    c = c.replace('("➕  Other Locations", "/")', '("➕  Zoco Root", os.path.expanduser("~/ZocoOS-Home"))')
    c = c.replace('("⚙  ZocoOS-UI", os.path.expanduser("~/ZocoOS-Home/ZocoOS-UI"))', '("⚙  Projects", os.path.expanduser("~/ZocoOS-Home/Projects"))')
    open(p, "w").write(c)
print("Isolated ZocoOS filesystem to ~/ZocoOS-Home!")
