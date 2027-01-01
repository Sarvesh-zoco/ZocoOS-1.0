from zoco_file_dialog import get_dark_open_file, get_dark_save_file
import sys, os, shutil, subprocess
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QListWidget, QListWidgetItem, QFileDialog)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon

IMG_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".bmp")

class FuturisticWallpaperPicker(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ZocoOS Neural Wallpaper Studio")
        self.resize(1060, 680)
        self.setStyleSheet("""
            QWidget { background: #070b14; color: #f8fafc; font-family: Sans; }
            QPushButton { background: #0f172a; color: #38bdf8; border: 1px solid #1e293b; border-radius: 11px; padding: 8px 16px; font-weight: bold; font-size: 13px; }
            QPushButton:hover { background: #0284c7; color: #ffffff; border: 1px solid #38bdf8; }
            QListWidget { background: #0b1120; border: 1px solid #1e293b; border-radius: 16px; padding: 12px; }
            QListWidget::item { background: #0f172a; border: 2px solid #1e293b; border-radius: 14px; padding: 8px; margin: 6px; color: #cbd5e1; font-weight: bold; }
            QListWidget::item:selected { border: 2px solid #38bdf8; background: #172554; color: #ffffff; }
            QListWidget::item:hover { border: 2px solid #6366f1; }
        """)

        l = QVBoxLayout(self); l.setContentsMargins(16, 14, 16, 14); l.setSpacing(12)

        top = QHBoxLayout()
        title = QLabel("✦  ZOCOOS WALLPAPER STUDIO  (Downloads & Wallpapers)")
        title.setStyleSheet("color:#38bdf8;font-size:15px;font-weight:bold;letter-spacing:1px;")
        browse_b = QPushButton("📂 Browse Any Folder..."); browse_b.clicked.connect(self.browse_other)
        apply_b = QPushButton("⚡ Apply Selected Wallpaper")
        apply_b.setStyleSheet("background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #0284c7,stop:1 #6366f1);color:white;border:none;border-radius:11px;padding:9px 20px;font-weight:bold;font-size:13px;")
        apply_b.clicked.connect(self.apply_selected)
        top.addWidget(title); top.addStretch(); top.addWidget(browse_b); top.addWidget(apply_b)
        l.addLayout(top)

        self.grid = QListWidget()
        self.grid.setViewMode(QListWidget.ViewMode.IconMode)
        self.grid.setIconSize(QSize(260, 150))
        self.grid.setGridSize(QSize(295, 200))
        self.grid.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.grid.setWordWrap(True)
        self.grid.itemDoubleClicked.connect(lambda _: self.apply_selected())
        l.addWidget(self.grid, 1)

        self.load_all()

    def load_all(self):
        self.grid.clear()
        seen = set()
        for folder, tag in (
            (os.path.expanduser("~/Downloads"), "Downloads"),
            (os.path.expanduser("~/ZocoOS-Home/Pictures/Wallpapers"), "Wallpapers"),
            (os.path.expanduser("~/ZocoOS-Home/Pictures"), "Pictures"),
        ):
            if not os.path.isdir(folder): continue
            files = sorted([os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(IMG_EXTS)], key=os.path.getmtime, reverse=True)
            for fp in files:
                if fp in seen: continue
                seen.add(fp)
                it = QListWidgetItem(QIcon(fp), f"{os.path.basename(fp)}\n[{tag}]")
                it.setData(Qt.ItemDataRole.UserRole, fp)
                self.grid.addItem(it)
        if self.grid.count() > 0:
            self.grid.setCurrentRow(0)

    def browse_other(self):
        fp, _ = (get_dark_open_file(self, "Select Wallpaper", os.path.expanduser("~/Downloads"), (".png", ".jpg", ".jpeg", ".webp", ".bmp")), "")
        if fp:
            self.set_wp(fp)

    def apply_selected(self):
        it = self.grid.currentItem()
        if it:
            self.set_wp(it.data(Qt.ItemDataRole.UserRole))

    def set_wp(self, fp):
        if not fp or not os.path.isfile(fp): return
        wp_dir = os.path.expanduser("~/ZocoOS-Home/Pictures/Wallpapers")
        os.makedirs(wp_dir, exist_ok=True)
        dst = os.path.join(wp_dir, os.path.basename(fp))
        if os.path.abspath(fp) != os.path.abspath(dst):
            shutil.copy2(fp, dst)
        open(os.path.expanduser("~/ZocoOS-UI/wallpaper.txt"), "w").write(dst)
        subprocess.Popen(["feh", "--bg-fill", dst], stderr=subprocess.DEVNULL)
        subprocess.Popen("pkill -f zoco_qt_desktop.py", shell=True)
        self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = FuturisticWallpaperPicker(); w.show(); sys.exit(app.exec())
