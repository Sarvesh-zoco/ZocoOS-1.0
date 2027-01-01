from zoco_file_dialog import get_dark_open_file, get_dark_save_file
import sys, os, shutil
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QScrollArea, QFileDialog, QMessageBox,
                             QListWidget, QListWidgetItem)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QPixmap, QTransform, QIcon

IMG_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif")

class ZocoPhotos(QWidget):
    def __init__(self, img_path=""):
        super().__init__()
        self.scale_f = 1.0
        self.fit_mode = True
        self.rot_deg = 0
        self.files = list()
        self.idx = 0
        self.cur_path = ""

        from PyQt6.QtGui import QIcon
        self.setWindowIcon(QIcon("/home/sarvam/ZocoOS-UI/icons/Zoco Photos.png"))
        self.setWindowTitle("Zoco Photos")
        self.resize(1120, 720)
        self.setStyleSheet("""
            QWidget { background: #090d16; color: #f8fafc; font-family: Sans; }
            QPushButton { background: #1e293b; color: #38bdf8; border: 1px solid #334155; border-radius: 10px; padding: 7px 14px; font-weight: bold; font-size: 12px; }
            QPushButton:hover { background: #2563eb; color: #ffffff; border: 1px solid #38bdf8; }
            QScrollArea { border: 1px solid #1e293b; border-radius: 14px; background: #05080f; }
            QListWidget { background: #0f172a; border: 1px solid #1e293b; border-radius: 12px; padding: 4px; }
            QListWidget::item { border-radius: 8px; padding: 4px; }
            QListWidget::item:selected { background: #1e3a8a; border: 2px solid #38bdf8; }
        """)

        l = QVBoxLayout(self); l.setContentsMargins(12, 10, 12, 10); l.setSpacing(8)

        # Top Toolbar
        top = QHBoxLayout(); top.setSpacing(8)
        for lbl, fn in (
            ("📂 Open", self.pick_file),
            ("◀ Prev", lambda: self.step(-1)),
            ("Next ▶", lambda: self.step(1)),
            ("🔍 +", lambda: self.zoom(1.25)),
            ("🔎 -", lambda: self.zoom(0.8)),
            ("⊡ Fit", self.reset_fit),
            ("↻ Rotate", self.rotate),
            ("🖼 Wallpaper", self.set_wallpaper),
            ("🗑 Delete", self.delete_image),
        ):
            b = QPushButton(lbl); b.clicked.connect(fn); top.addWidget(b)

        top.addStretch()
        self.lbl_info = QLabel("Zoco Photos"); self.lbl_info.setStyleSheet("color:#cbd5e1;font-weight:bold;font-size:12px;")
        top.addWidget(self.lbl_info)
        l.addLayout(top)

        # Main Image Canvas
        self.scroll = QScrollArea(); self.scroll.setWidgetResizable(True)
        self.img_lbl = QLabel("Click '📂 Open' or double-click any image in Zoco Files Pro")
        self.img_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_lbl.setStyleSheet("color:#94a3b8;font-size:15px;")
        self.scroll.setWidget(self.img_lbl)
        l.addWidget(self.scroll, 1)

        # Bottom Filmstrip Gallery Bar
        self.strip = QListWidget()
        self.strip.setFlow(QListWidget.Flow.LeftToRight)
        self.strip.setWrapping(False)
        self.strip.setFixedHeight(88)
        self.strip.setIconSize(QSize(68, 68))
        self.strip.itemClicked.connect(self.on_strip_click)
        l.addWidget(self.strip)

        if img_path and os.path.isfile(img_path):
            self.load_image(img_path)
        else:
            for d in (os.path.expanduser("~/Downloads"), os.path.expanduser("~/ZocoOS-Home/Pictures")):
                if os.path.isdir(d):
                    imgs = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith(IMG_EXTS)]
                    if imgs:
                        self.load_image(imgs.pop()); break

    def load_image(self, path):
        self.cur_path = os.path.abspath(path)
        folder = os.path.dirname(self.cur_path)
        self.files = [os.path.join(folder, f) for f in sorted(os.listdir(folder)) if f.lower().endswith(IMG_EXTS)]
        if self.cur_path in self.files:
            self.idx = self.files.index(self.cur_path)
        self.fit_mode = True; self.scale_f = 1.0; self.rot_deg = 0
        self.rebuild_strip()
        self.render()

    def rebuild_strip(self):
        self.strip.clear()
        for i, fp in enumerate(self.files[:60]):
            it = QListWidgetItem(QIcon(fp), "")
            it.setData(Qt.ItemDataRole.UserRole, fp)
            it.setToolTip(os.path.basename(fp))
            self.strip.addItem(it)
            if i == self.idx:
                self.strip.setCurrentItem(it)

    def on_strip_click(self, it):
        fp = it.data(Qt.ItemDataRole.UserRole)
        if fp and os.path.isfile(fp):
            self.cur_path = fp
            if fp in self.files: self.idx = self.files.index(fp)
            self.fit_mode = True; self.rot_deg = 0; self.render()

    def render(self):
        if not self.cur_path or not os.path.isfile(self.cur_path): return
        pix = QPixmap(self.cur_path)
        if pix.isNull():
            self.img_lbl.setText("Unable to open image file."); return
        orig_w, orig_h = pix.width(), pix.height()
        if self.rot_deg:
            pix = pix.transformed(QTransform().rotate(self.rot_deg), Qt.TransformationMode.SmoothTransformation)
        if self.fit_mode:
            vw = max(320, self.scroll.viewport().width() - 24)
            vh = max(240, self.scroll.viewport().height() - 24)
            scaled = pix.scaled(vw, vh, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        else:
            tw = max(80, int(pix.width() * self.scale_f))
            scaled = pix.scaledToWidth(tw, Qt.TransformationMode.SmoothTransformation)
        self.img_lbl.setPixmap(scaled)
        self.setWindowTitle(f"Zoco Photos — {os.path.basename(self.cur_path)}")
        self.lbl_info.setText(f"{os.path.basename(self.cur_path)}   •   {orig_w}×{orig_h}   ({self.idx + 1}/{max(1, len(self.files))})")

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if self.fit_mode and self.cur_path:
            self.render()

    def step(self, d):
        if not self.files: return
        self.idx = (self.idx + d) % len(self.files)
        self.cur_path = self.files[self.idx]
        self.strip.setCurrentRow(self.idx)
        self.fit_mode = True; self.rot_deg = 0; self.render()

    def zoom(self, f):
        self.fit_mode = False
        self.scale_f = max(0.15, min(5.0, self.scale_f * f))
        self.render()

    def reset_fit(self):
        self.fit_mode = True; self.scale_f = 1.0; self.render()

    def rotate(self):
        self.rot_deg = (self.rot_deg + 90) % 360
        self.render()

    def pick_file(self):
        fp, _ = (get_dark_open_file(self, "Open Photo", os.path.expanduser("~/Downloads"), (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif")), "")
        if fp: self.load_image(fp)

    def set_wallpaper(self):
        if not self.cur_path: return
        open(os.path.expanduser("~/ZocoOS-UI/wallpaper.txt"), "w").write(self.cur_path)
        QMessageBox.information(self, "Wallpaper Updated", f"Set '{os.path.basename(self.cur_path)}' as your ZocoOS desktop wallpaper!")

    def delete_image(self):
        if not self.cur_path or not os.path.isfile(self.cur_path): return
        trash = os.path.expanduser("~/ZocoOS-Home/.Trash")
        os.makedirs(trash, exist_ok=True)
        shutil.move(self.cur_path, os.path.join(trash, os.path.basename(self.cur_path)))
        self.files.pop(self.idx)
        if self.files:
            self.idx = self.idx % len(self.files)
            self.load_image(self.files[self.idx])
        else:
            self.cur_path = ""; self.img_lbl.clear(); self.img_lbl.setText("Folder is empty"); self.strip.clear()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    arg = sys.argv.pop(1) if len(sys.argv) > 1 else ""
    w = ZocoPhotos(arg); w.show(); sys.exit(app.exec())
