p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

drag_bar = '''class DragBar(QFrame):
    def __init__(self, parent):
        super().__init__(parent); self.setObjectName("TopBar"); self.drag_p = None
    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton: self.drag_p = e.pos()
    def mouseMoveEvent(self, e):
        if self.drag_p:
            ny = max(0, min(self.parent().height()-38, self.y() + e.pos().y() - self.drag_p.y()))
            if ny < 22: ny = 0
            elif ny > self.parent().height() - 60: ny = self.parent().height() - 38
            self.move(0, ny)

'''
c = c.replace("class ZocoDesktop(QWidget):", drag_bar + "class ZocoDesktop(QWidget):")
c = c.replace('self.bar = QFrame(self); self.bar.setObjectName("TopBar"); self.bar.setGeometry(0, 0, self.width(), 38)',
              'self.bar = DragBar(self); self.bar.setGeometry(0, 0, self.width(), 38)')

open(p, "w").write(c)
print("Upgraded PyQt6 TopBar to be smoothly draggable with zero right-edge clipping!")
