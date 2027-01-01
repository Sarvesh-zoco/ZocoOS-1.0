code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()
code = code.replace('subprocess.Popen(["xterm",', 'p = subprocess.Popen(["xterm",')
code = code.replace('"-e", "bash", "--norc", "-c", "alias ls=\'ls --color=auto\'; exec bash --norc -i"], env=env)',
                    '"-e", "bash", "--norc", "-c", "alias ls=\'ls --color=auto\'; exec bash --norc -i"], env=env)\n    box.bind("<Configure>", lambda e: subprocess.Popen(["xdotool", "search", "--sync", "--pid", str(p.pid), "windowsize", str(e.width), str(e.height)], stderr=subprocess.DEVNULL))')
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Auto-resize wired up!")
