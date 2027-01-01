p = "/home/sarvam/ZocoOS-UI/zoco_desktop.py"
c = open(p).read()

# Switch from "-type", "desktop" to "-type", "splash" so GNOME's host icons stay hidden underneath
c = c.replace('root.attributes("-type", "desktop")', 'root.attributes("-type", "splash")')

open(p, "w").write(c)
print("Fixed icon bleed—GNOME host icons are now hidden!")
