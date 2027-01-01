p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

c = c.replace("QWidget, QFrame", "QMainWindow, QWidget, QFrame")
c = c.replace("class ZocoDesktop(QWidget):", "class ZocoDesktop(QMainWindow):")
c = c.replace("self.setObjectName(\"Root\"); self.setStyleSheet(QSS); self.showFullScreen()",
              "canvas = QWidget(); canvas.setObjectName('Root'); self.setCentralWidget(canvas); self.setStyleSheet(QSS); self.setWindowFlags(Qt.WindowType.FramelessWindowHint)")
c = c.replace("(self)", "(canvas)").replace("self.width()", "W").replace("self.height()", "H")
c = c.replace("t = QTimer(canvas)", "t = QTimer(self)")
c = c.replace("w = ZocoDesktop(); sys.exit(app.exec())", "w = ZocoDesktop(); w.show(); sys.exit(app.exec())")

open(p, "w").write(c)
print("Converted ZocoDesktop to QMainWindow with central canvas!")
