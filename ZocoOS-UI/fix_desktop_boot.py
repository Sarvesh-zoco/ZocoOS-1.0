p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

if "sys.exit(app.exec())" not in c:
    c += '''

app = QApplication(sys.argv)
w = ZocoDesktop()
w.showFullScreen()
sys.exit(app.exec())
'''
    open(p, "w").write(c)
    print("Restored QApplication boot block!")
else:
    print("Boot block already present!")
