code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

old_block = '''root.update_idletasks()
MAX_Y = root.winfo_height() - 340
note_card.place(x=W-560, y=MAX_Y, width=560, height=340)'''

new_block = '''root.update()
MAX_Y = (H - 54) - root.winfo_rooty() - 340
note_card.place(x=W-560, y=MAX_Y, width=560, height=340)'''

code = code.replace(old_block, new_block)
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Exact bottom taskbar boundary calculated!")
