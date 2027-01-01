import sys, os, time, subprocess
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QHBoxLayout, QVBoxLayout, QPushButton,
                             QLabel, QFrame, QRubberBand)
from PyQt6.QtCore import Qt, QRect, QPoint, QSize, QTimer
from PyQt6.QtGui import QPixmap

SAVE_DIR = os.path.expanduser("~/ZocoOS-Home/Pictures/Screenshots")

class ZocoScreenshotUI(QWidget):
    def __init__(self):
        super().__init__()
        self.mode = "area"
        self.origin = QPoint()
        self.sel_rect = QRect()
        os.makedirs(SAVE_DIR, exist_ok=True)

        # Grab full desktop immediately before showing overlay so screen freezes cleanly
        self.full_pix = QApplication.primaryScreen().grabWindow(0)

        self.setWindowTitle("Zoco Screenshot")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.BypassWindowManagerHint)
        self.setGeometry(QApplication.primaryScreen().geometry())
        self.setCursor(Qt.CursorShape.CrossCursor)

        self.bg_lbl = QLabel(self)
        self.bg_lbl.setGeometry(self.rect())
        self.bg_lbl.setPixmap(self.full_pix)

        self.dim = QFrame(self)
        self.dim.setGeometry(self.rect())
        self.dim.setStyleSheet("background: rgba(9, 13, 22, 0.42);")

        self.rubber = QRubberBand(QRubberBand.Shape.Rectangle, self)

        # Floating GNOME-Style Bottom Control Pill (Selection | Screen | Window | Capture | Close)
        self.bar = QFrame(self)
        self.bar.setStyleSheet("""
            QFrame { background: #1e222a; border: 1px solid #3f4451; border-radius: 22px; }
            QPushButton { background: transparent; color: #cbd5e1; border: none; border-radius: 14px; padding: 9px 16px; font-weight: bold; font-size: 13px; }
            QPushButton:hover { background: #2c313c; color: #ffffff; }
        """)
        bl = QHBoxLayout(self.bar); bl.setContentsMargins(14, 8, 14, 8); bl.setSpacing(8)

        self.btn_area = QPushButton("📐  Selection")
        self.btn_scr = QPushButton("🖥  Screen")
        self.btn_win = QPushButton("🪟  Window")
        self.btn_cap = QPushButton("📸  Capture")
        self.btn_cap.setStyleSheet("background:#2563eb;color:#ffffff;border-radius:16px;padding:9px 20px;font-weight:bold;font-size:13px;")
        self.btn_cls = QPushButton("✕")

        self.btn_area.clicked.connect(lambda: self.set_mode("area"))
        self.btn_scr.clicked.connect(lambda: self.set_mode("screen"))
        self.btn_win.clicked.connect(lambda: self.set_mode("window"))
        self.btn_cap.clicked.connect(self.do_capture)
        self.btn_cls.clicked.connect(self.close)

        for b in (self.btn_area, self.btn_scr, self.btn_win, self.btn_cap, self.btn_cls):
            bl.addWidget(b)

        self.bar.adjustSize()
        self.bar.move((self.width() - self.bar.width()) // 2, self.height() - self.bar.height() - 48)
        self.set_mode("area")

    def set_mode(self, m):
        self.mode = m
        active_css = "background:#38bdf8;color:#090d16;border-radius:14px;padding:9px 16px;font-weight:bold;font-size:13px;"
        idle_css = "background:transparent;color:#cbd5e1;border:none;border-radius:14px;padding:9px 16px;font-weight:bold;font-size:13px;"
        self.btn_area.setStyleSheet(active_css if m == "area" else idle_css)
        self.btn_scr.setStyleSheet(active_css if m == "screen" else idle_css)
        self.btn_win.setStyleSheet(active_css if m == "window" else idle_css)

        if m == "screen":
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.sel_rect = self.rect()
            self.rubber.setGeometry(self.sel_rect)
            self.rubber.show()
        elif m == "window":
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            self.rubber.hide()
        else:
            self.setCursor(Qt.CursorShape.CrossCursor)
            if self.sel_rect.width() < 10:
                w, h = 520, 340
                self.sel_rect = QRect((self.width() - w) // 2, (self.height() - h) // 2, w, h)
            self.rubber.setGeometry(self.sel_rect)
            self.rubber.show()
        self.bar.raise_()

    def mousePressEvent(self, e):
        if self.mode == "area" and e.button() == Qt.MouseButton.LeftButton:
            self.origin = e.position().toPoint()
            self.sel_rect = QRect(self.origin, QSize())
            self.rubber.setGeometry(self.sel_rect)
            self.rubber.show()
            self.bar.raise_()

    def mouseMoveEvent(self, e):
        if self.mode == "area" and not self.origin.isNull():
            self.sel_rect = QRect(self.origin, e.position().toPoint()).normalized()
            self.rubber.setGeometry(self.sel_rect)
            self.bar.raise_()

    def mouseReleaseEvent(self, e):
        if self.mode == "area":
            self.origin = QPoint()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key.Key_Escape:
            self.close()
        elif e.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.do_capture()

    def do_capture(self):
        from PyQt6.QtGui import QImage
        tmp_f = "/tmp/zoco_clip_shot.png"
        self.hide()
        QApplication.processEvents()
        if self.mode == "window":
            subprocess.run(["scrot", "-u", tmp_f], stderr=subprocess.DEVNULL)
            qimg = QImage(tmp_f)
        elif self.mode == "area" and self.sel_rect.width() > 5 and self.sel_rect.height() > 5:
            qimg = self.full_pix.copy(self.sel_rect).toImage()
            qimg.save(tmp_f, "PNG")
        else:
            qimg = self.full_pix.toImage()
            qimg.save(tmp_f, "PNG")

        if not qimg.isNull():
            QApplication.clipboard().setImage(qimg)
            subprocess.Popen(["xclip", "-selection", "clipboard", "-t", "image/png", "-i", tmp_f], stderr=subprocess.DEVNULL)
            subprocess.Popen(["notify-send", "ZocoOS Screenshot", "Copied to clipboard! Open Zoco Paint and press Ctrl+V to edit or save."])
        self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = ZocoScreenshotUI()
    w.show()
    sys.exit(app.exec())
