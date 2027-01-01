p = "/home/sarvam/ZocoOS-UI/zoco_files.py"
c = open(p).read()
c = c.replace("from tkinter import simpledialog, messagebox\n    fctx =", "    from tkinter import simpledialog, messagebox\n    fctx =")
open(p, "w").write(c)
print("Fixed indentation cleanly!")
