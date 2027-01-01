p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

drag_note_cls = '''class DragNote(QFrame):
    def __init__(self, parent):
        super().__init__(parent); self.setObjectName("Note"); self.dp = None; self.setCursor(Qt.CursorShape.SizeAllCursor)
    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton: self.dp = e.pos()
    def mouseMoveEvent(self, e):
        if self.dp:
            pw, ph = self.parent().width(), self.parent().height()
            nx = max(0, min(pw - self.width(), self.x() + e.pos().x() - self.dp.x()))
            ny = max(40, min(ph - self.height(), self.y() + e.pos().y() - self.dp.y()))
            self.move(nx, ny)

'''
c = c.replace("class ZocoDesktop(QMainWindow):", drag_note_cls + "class ZocoDesktop(QMainWindow):")
c = c.replace('nc = QFrame(canvas); nc.setObjectName("Note");', 'nc = DragNote(canvas);')
open(p, "w").write(c)
print("Sticky Note is now smoothly draggable anywhere on the desktop!")
