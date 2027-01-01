code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()
start = code.index("def open_terminal():")
end = code.index("def open_settings():")

real_debian_term = '''def open_terminal():
    env = os.environ.copy()
    env["PROMPT_COMMAND"] = r'PS1="\\[\\e[1;32m\\]sarvam@zocoos\\[\\e[0m\\]:\\[\\e[1;34m\\]\\w\\[\\e[0m\\]\\$ "'
    term_bin = "gnome-terminal" if subprocess.call(["which", "gnome-terminal"], stdout=subprocess.DEVNULL) == 0 else "xfce4-terminal"
    subprocess.Popen([term_bin, "--title=sarvam@zocoos: ~"], env=env)

'''
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code[:start] + real_debian_term + code[end:])
print("Switched to native Debian terminal!")
