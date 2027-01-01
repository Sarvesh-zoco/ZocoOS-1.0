code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

# 1. Unify whole desktop, top bar & tiles to the deep #121212 obsidian color of the Sticky Note
code = code.replace('#1e1e1e', '#121212').replace('#181818', '#121212').replace('#262626', '#18181b')

# 2. Remove the duplicate second titlebar so the top Activities bar sits flush at y=0
code = code.replace('root.geometry(f"{W}x{H}+0+0");', 'root.overrideredirect(True); root.geometry(f"{W}x{H-34}+0+34");')
code = code.replace('MAX_Y = H - root.winfo_rooty() - 340', 'MAX_Y = (H - 34) - 340')

open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Unified entire desktop to #121212 obsidian & removed duplicate titlebar!")
