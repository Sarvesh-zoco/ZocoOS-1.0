p = "/home/sarvam/ZocoOS-UI/zoco_desktop.py"
c = open(p).read()

# Replace unmanaged overrideredirect(True) on root with proper X11 desktop window type
c = c.replace('root.overrideredirect(True); root.geometry(f"{W}x{H-34}+0+34");',
              'root.attributes("-type", "desktop"); root.geometry(f"{W}x{H-34}+0+34");')

open(p, "w").write(c)
print("Set root as proper X11 desktop background layer!")
