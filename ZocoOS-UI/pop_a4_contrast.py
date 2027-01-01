p = "/home/sarvam/ZocoOS-UI/zoco_word_pro.py"
c = open(p).read()

c = c.replace("QInputDialog, QSlider, QFrame)", "QInputDialog, QSlider, QFrame, QGraphicsDropShadowEffect)")
c = c.replace("QColorDialog, QTabWidget", "QColorDialog, QTabWidget")
c = c.replace("from PyQt6.QtGui import QFont", "from PyQt6.QtGui import QFont, QColor")
c = c.replace("background:#d4d4d4;", "background:#b8b8b8;")
c = c.replace('self.ed.setFixedSize(572, 808)',
              'self.ed.setFixedSize(572, 808); sh = QGraphicsDropShadowEffect(); sh.setBlurRadius(22); sh.setOffset(0, 4); sh.setColor(QColor(0, 0, 0, 95)); self.ed.setGraphicsEffect(sh)')

open(p, "w").write(c)
print("Added high-contrast #b8b8b8 desk + realistic A4 page drop shadow!")
