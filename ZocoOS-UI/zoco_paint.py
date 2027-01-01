from zoco_file_dialog import get_dark_open_file, get_dark_save_file
import sys, os
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QSlider, QColorDialog, QFileDialog, QInputDialog,
                             QScrollArea, QMessageBox)
from PyQt6.QtCore import Qt, QPoint, QRect
from PyQt6.QtGui import QPainter, QPen, QColor, QImage, QPixmap, QFont, QShortcut, QKeySequence

class PaintCanvas(QWidget):
    def __init__(self, parent_app):
        super().__init__()
        self.app = parent_app
        self.img = QImage(1280, 760, QImage.Format.Format_ARGB32)
        self.img.fill(QColor("#ffffff"))
        self.undo_stack = list()
        self.drawing = False
        self.start_pt = QPoint()
        self.last_pt = QPoint()
        self.cur_pt = QPoint()
        self.tool = "pen"
        self.pen_color = QColor("#0f172a")
        self.pen_size = 4
        self.setFixedSize(self.img.size())

    def push_undo(self):
        self.undo_stack.append(self.img.copy())
        if len(self.undo_stack) > 25:
            self.undo_stack.pop(0)

    def undo(self):
        if self.undo_stack:
            self.img = self.undo_stack.pop()
            self.setFixedSize(self.img.size())
            self.update()

    def clear_canvas(self):
        self.push_undo()
        self.img.fill(QColor("#ffffff"))
        self.update()

    def paste_clipboard(self):
        cb = QApplication.clipboard()
        clip_img = cb.image()
        if clip_img.isNull():
            QMessageBox.information(self, "Clipboard Empty", "Press PrtSc first to capture a screenshot, then press Ctrl + V in Zoco Paint!")
            return
        self.push_undo()
        self.img = clip_img.convertToFormat(QImage.Format.Format_ARGB32)
        self.setFixedSize(self.img.size())
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.drawImage(0, 0, self.img)
        if self.drawing and self.tool in ("line", "rect", "circle"):
            p.setPen(QPen(self.pen_color, self.pen_size, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            r = QRect(self.start_pt, self.cur_pt).normalized()
            if self.tool == "line":
                p.drawLine(self.start_pt, self.cur_pt)
            elif self.tool == "rect":
                p.drawRect(r)
            elif self.tool == "circle":
                p.drawEllipse(r)

    def mousePressEvent(self, e):
        if e.button() != Qt.MouseButton.LeftButton: return
        pt = e.position().toPoint()
        if self.tool == "text":
            txt, ok = QInputDialog.getText(self, "Insert Text", "Enter text:")
            if ok and txt:
                self.push_undo()
                p = QPainter(self.img)
                p.setPen(QPen(self.pen_color))
                p.setFont(QFont("Sans", max(12, self.pen_size * 4), QFont.Weight.Bold))
                p.drawText(pt, txt)
                p.end()
                self.update()
            return
        self.push_undo()
        self.drawing = True
        self.start_pt = pt
        self.last_pt = pt
        self.cur_pt = pt

    def mouseMoveEvent(self, e):
        if not self.drawing: return
        pt = e.position().toPoint()
        self.cur_pt = pt
        if self.tool in ("pen", "eraser"):
            p = QPainter(self.img)
            col = QColor("#ffffff") if self.tool == "eraser" else self.pen_color
            sz = self.pen_size * 3 if self.tool == "eraser" else self.pen_size
            p.setPen(QPen(col, sz, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.drawLine(self.last_pt, pt)
            p.end()
            self.last_pt = pt
        self.update()

    def mouseReleaseEvent(self, e):
        if not self.drawing: return
        self.drawing = False
        pt = e.position().toPoint()
        if self.tool in ("line", "rect", "circle"):
            p = QPainter(self.img)
            p.setPen(QPen(self.pen_color, self.pen_size, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            r = QRect(self.start_pt, pt).normalized()
            if self.tool == "line":
                p.drawLine(self.start_pt, pt)
            elif self.tool == "rect":
                p.drawRect(r)
            elif self.tool == "circle":
                p.drawEllipse(r)
            p.end()
        self.update()

class ZocoPaint(QWidget):
    def __init__(self, open_path=""):
        super().__init__()
        from PyQt6.QtGui import QIcon
        self.setWindowIcon(QIcon("/home/sarvam/ZocoOS-UI/icons/Zoco Paint.png"))
        self.setWindowTitle("Zoco Paint")
        self.resize(1220, 780)
        self.setStyleSheet("""
            QWidget { background: #090d16; color: #f8fafc; font-family: Sans; }
            QPushButton { background: #1e293b; color: #e2e8f0; border: 1px solid #334155; border-radius: 9px; padding: 6px 11px; font-weight: bold; font-size: 12px; }
            QPushButton:hover { background: #2563eb; color: #ffffff; border: 1px solid #38bdf8; }
            QScrollArea { border: 1px solid #1e293b; border-radius: 12px; background: #05080f; }
        """)

        l = QVBoxLayout(self); l.setContentsMargins(10, 8, 10, 10); l.setSpacing(8)
        tb = QHBoxLayout(); tb.setSpacing(6)

        self.canvas = PaintCanvas(self)

        for lbl, tname in (
            ("✏ Pen", "pen"),
            ("🧽 Eraser", "eraser"),
            ("╱ Line", "line"),
            ("▭ Rect", "rect"),
            ("◯ Circle", "circle"),
            ("🔤 Text", "text"),
        ):
            b = QPushButton(lbl)
            b.clicked.connect(lambda _, t=tname: setattr(self.canvas, "tool", t))
            tb.addWidget(b)

        for hx in ("#0f172a", "#ef4444", "#2563eb", "#16a34a", "#eab308", "#a855f7", "#ffffff"):
            sw = QPushButton("")
            sw.setFixedSize(26, 26)
            sw.setStyleSheet(f"background:{hx};border:2px solid #475569;border-radius:13px;")
            sw.clicked.connect(lambda _, c=hx: (setattr(self.canvas, "pen_color", QColor(c)), setattr(self.canvas, "tool", "pen")))
            tb.addWidget(sw)

        pick_b = QPushButton("🎨 Color"); pick_b.clicked.connect(self.pick_color); tb.addWidget(pick_b)

        sz_lbl = QLabel("Size:"); tb.addWidget(sz_lbl)
        sl = QSlider(Qt.Orientation.Horizontal); sl.setRange(1, 32); sl.setValue(4); sl.setFixedWidth(85)
        sl.valueChanged.connect(lambda v: setattr(self.canvas, "pen_size", v))
        tb.addWidget(sl)

        tb.addStretch()
        paste_b = QPushButton("📋 Paste (Ctrl+V)"); paste_b.clicked.connect(self.canvas.paste_clipboard)
        undo_b = QPushButton("↶ Undo"); undo_b.clicked.connect(self.canvas.undo)
        clr_b = QPushButton("🗑 Clear"); clr_b.clicked.connect(self.canvas.clear_canvas)
        open_b = QPushButton("📂 Open"); open_b.clicked.connect(self.open_img)
        save_b = QPushButton("💾 Save"); save_b.setStyleSheet("background:#16a34a;color:white;border:none;border-radius:9px;padding:6px 14px;font-weight:bold;")
        save_b.clicked.connect(self.save_img)
        for b in (paste_b, undo_b, clr_b, open_b, save_b): tb.addWidget(b)
        l.addLayout(tb)

        sc = QScrollArea(); sc.setAlignment(Qt.AlignmentFlag.AlignCenter); sc.setWidget(self.canvas)
        l.addWidget(sc, 1)

        QShortcut(QKeySequence("Ctrl+V"), self, self.canvas.paste_clipboard)
        QShortcut(QKeySequence("Ctrl+Z"), self, self.canvas.undo)
        QShortcut(QKeySequence("Ctrl+S"), self, self.save_img)

        if open_path and os.path.isfile(open_path):
            im = QImage(open_path)
            if not im.isNull():
                self.canvas.img = im.convertToFormat(QImage.Format.Format_ARGB32)
                self.canvas.setFixedSize(self.canvas.img.size())

    def pick_color(self):
        c = QColorDialog.getColor(self.canvas.pen_color, self)
        if c.isValid():
            self.canvas.pen_color = c
            self.canvas.tool = "pen"

    def open_img(self):
        fp, _ = (get_dark_open_file(self, "Open Image", os.path.expanduser("~/Downloads"), (".png", ".jpg", ".jpeg", ".webp", ".bmp")), "")
        if fp:
            self.canvas.push_undo()
            self.canvas.img = QImage(fp).convertToFormat(QImage.Format.Format_ARGB32)
            self.canvas.setFixedSize(self.canvas.img.size())
            self.canvas.update()

    def save_img(self):
        default_dir = os.path.expanduser("~/ZocoOS-Home/Pictures/Screenshots")
        os.makedirs(default_dir, exist_ok=True)
        fp, _ = (get_dark_save_file(self, "Save Image", default_dir, "Capture.png", (".png", ".jpg")), "")
        if fp:
            self.canvas.img.save(fp)
            QMessageBox.information(self, "Saved", f"Saved image to:\n{fp}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    arg = sys.argv.pop(1) if len(sys.argv) > 1 else ""
    w = ZocoPaint(arg); w.show(); sys.exit(app.exec())
