import random, math
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QTimer, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QRadialGradient

class NeuralCanvas(QWidget):
    def __init__(self, parent):
        super().__init__(parent); self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.pts = [[random.randint(0, 1920), random.randint(0, 1080), random.uniform(-0.7, 0.7), random.uniform(-0.7, 0.7)] for _ in range(42)]
        self.mx, self.my = 960, 540
        t = QTimer(self); t.timeout.connect(self.step); t.start(35)

    def step(self):
        if not self.isVisible(): return
        w, h = max(1, self.width()), max(1, self.height())
        for p in self.pts:
            p[0] = (p[0] + p[2]) % w; p[1] = (p[1] + p[3]) % h
        self.update()

    def paintEvent(self, e):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        g = QRadialGradient(self.mx, self.my, 420); g.setColorAt(0, QColor("#111b2e")); g.setColorAt(1, QColor("#090b10"))
        p.fillRect(self.rect(), g)
        for i, a in enumerate(self.pts):
            for b in self.pts[i+1:]:
                d = math.hypot(a[0]-b[0], a[1]-b[1])
                if d < 145:
                    p.setPen(QPen(QColor(56, 189, 248, int(130*(1 - d/145))), 1.2))
                    p.drawLine(QPointF(a[0], a[1]), QPointF(b[0], b[1]))
            p.setBrush(QColor("#38bdf8")); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(QPointF(a[0], a[1]), 2.6, 2.6)
