from zoco_win_kit import wrap_zoco_window
import sys, os
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QListWidget, QPushButton
from PyQt6.QtCore import Qt

HIST_F = os.path.expanduser("~/ZocoOS-UI/clip_hist.txt")
QSS = """
QWidget { background: #0d0f14; color: #f8fafc; font-family: Sans; }
QListWidget { background: #161a24; border: 1px solid #38bdf8; border-radius: 14px; padding: 8px; font-size: 12px; }
QPushButton { background: #2563eb; color: white; border-radius: 10px; padding: 6px 14px; font-weight: bold; }
"""

class ClipVault(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowTitle("ZocoOS Clipboard Vault"); self.resize(460, 420); self.setStyleSheet(QSS)
        lay = QVBoxLayout(self); hdr = QLabel("📋  Clipboard History (Click to Copy)"); hdr.setStyleSheet("font-size:15px;font-weight:bold;color:#38bdf8;"); lay.addWidget(hdr)
        self.lst = QListWidget(); items = open(HIST_F).read().splitlines() if os.path.isfile(HIST_F) else []
        for x in reversed(items[-25:]): self.lst.addItem(x)
        self.lst.itemClicked.connect(lambda it: QApplication.clipboard().setText(it.text())); lay.addWidget(self.lst)
        clr = QPushButton("Clear History"); clr.clicked.connect(lambda: (open(HIST_F, "w").close(), self.lst.clear())); lay.addWidget(clr)

app = QApplication(sys.argv); w = ClipVault(); shell = wrap_zoco_window(w, w.windowTitle()); sys.exit(app.exec())
