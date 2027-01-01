for fn in ["zoco_apps_qt.py", "zoco_settings_qt.py", "zoco_sys_apps.py", "zoco_media_ai.py", "zoco_extras_qt.py"]:
    p = f"/home/sarvam/ZocoOS-UI/{fn}"
    c = open(p).read()
    if "zoco_win_kit" not in c: c = "from zoco_win_kit import wrap_zoco_window\n" + c
    c = c.replace("w.show();", "shell = wrap_zoco_window(w, w.windowTitle());")
    open(p, "w").write(c)
print("Upgraded every ZocoOS & Office app with unified — ⬜ ✕ controls!")
