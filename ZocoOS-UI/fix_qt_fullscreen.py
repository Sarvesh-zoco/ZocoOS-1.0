p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()
c = c.replace('self.showFullScreen()', 'self.setWindowFlags(Qt.WindowType.FramelessWindowHint); self.setGeometry(QApplication.primaryScreen().geometry()); self.show()')
open(p, "w").write(c)
print("Configured true frameless fullscreen geometry!")
