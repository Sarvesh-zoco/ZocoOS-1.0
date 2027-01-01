code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

# 1. Keep every Toplevel window floating above the desktop without hiding the bottom taskbar
code = code.replace('w = tk.Toplevel(root);', 'w = tk.Toplevel(root); w.transient(root);')

# 2. Enable colorized ls & grep automatically inside Zoco Terminal
code = code.replace('"bash", "--norc", "-i"', '"bash", "--norc", "-c", "alias ls=\'ls --color=auto\'; exec bash --norc -i"')

open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Fixed floating windows & auto-color ls!")
