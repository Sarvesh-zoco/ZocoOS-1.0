code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

# Measure root's actual inner height (excluding GNOME top bar & window titlebar)
old_pos = 'note_card.place(x=W-560, y=H-394, width=560, height=340)'
new_pos = '''root.update_idletasks()
MAX_Y = root.winfo_height() - 340
note_card.place(x=W-560, y=MAX_Y, width=560, height=340)'''

code = code.replace(old_pos, new_pos)
code = code.replace('min(H-394,', 'min(MAX_Y,')

open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Aligned Sticky Note to exact inner desktop height!")
