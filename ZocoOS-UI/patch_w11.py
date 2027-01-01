code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

# 1. Enlarge desktop shortcut cards to proper Windows 11 proportions (115x92)
code = code.replace('font=("Sans", 9, "bold"), width=11, height=3', 'font=("Sans", 11, "bold"), width=12, height=4')
code = code.replace('pady=7, sticky="w"', 'pady=10, padx=6, sticky="w"')

# 2. Enlarge taskbar height (54px) & center the Windows 11 Start + app buttons
code = code.replace('bg="#070b14", height=46', 'bg="#070b14", height=54')
code = code.replace('win_btn(tb, "  ::  Zoco  ", "#2563eb", "#3b82f6", font=("Sans", 10, "bold"), padx=12, pady=6, command=toggle_start).pack(side="left", padx=8, pady=5)',
                    'center_bar = tk.Frame(tb, bg="#070b14"); center_bar.place(relx=0.5, rely=0.5, anchor="center")\nwin_btn(center_bar, "  ⊞  Zoco  ", "#2563eb", "#3b82f6", font=("Sans", 11, "bold"), padx=16, pady=8, command=toggle_start).pack(side="left", padx=6)')
code = code.replace('slot = tk.Frame(tb, bg="#070b14"); slot.pack(side="left", padx=3, pady=4)',
                    'slot = tk.Frame(center_bar, bg="#070b14"); slot.pack(side="left", padx=5, pady=4)')
code = code.replace('font=("Sans", 9), padx=12, pady=5', 'font=("Sans", 10, "bold"), padx=16, pady=7')

# 3. Center and enlarge the Windows 11 Start Menu (420x460) above the centered taskbar
code = code.replace('sm.place(x=8, y=H-280, width=220, height=225)',
                    'sm.place(x=(W-420)//2, y=H-525, width=420, height=460)')
code = code.replace('font=("Sans", 9, "bold"), pady=5', 'font=("Sans", 11, "bold"), pady=10')

open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Upgraded to Windows 11 proportions!")
