import sys, os, shutil, subprocess, zipfile
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QLineEdit, QListWidget, QListWidgetItem,
                             QFrame, QInputDialog, QMessageBox, QSplitter, QTextEdit)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon, QPixmap

IMG_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif")

class ZocoFilesPro(QWidget):
    def __init__(self, start_dir=""):
        super().__init__()
        self.home = os.path.expanduser("~")
        self.zhome = os.path.join(self.home, "ZocoOS-Home")
        os.makedirs(self.zhome, exist_ok=True)
        self.cur = start_dir if (start_dir and os.path.isdir(start_dir)) else self.home
        self.history = list()
        self.clip_path = ""
        self.clip_cut = False
        self.grid_mode = True

        self.setWindowTitle("Zoco Files Pro")
        self.resize(1180, 720)
        self.setStyleSheet("""
            QWidget { background: #090d16; color: #f8fafc; font-family: Sans; }
            QFrame#SideBar { background: #0f172a; border: 1px solid #1e293b; border-radius: 16px; }
            QFrame#PreviewBox { background: #0f172a; border: 1px solid #1e293b; border-radius: 16px; }
            QPushButton { background: #1e293b; color: #e2e8f0; border: 1px solid #334155; border-radius: 10px; padding: 7px 12px; font-weight: bold; font-size: 12px; }
            QPushButton:hover { background: #2563eb; color: #ffffff; border: 1px solid #38bdf8; }
            QPushButton#PlaceBtn { text-align: left; padding: 9px 14px; background: transparent; border: none; border-radius: 10px; font-size: 13px; }
            QPushButton#PlaceBtn:hover { background: #1e293b; color: #38bdf8; }
            QLineEdit { background: #0f172a; color: #f8fafc; border: 1px solid #334155; border-radius: 10px; padding: 7px 12px; font-size: 13px; }
            QLineEdit:focus { border: 1px solid #38bdf8; }
            QListWidget { background: #0b1120; border: 1px solid #1e293b; border-radius: 14px; padding: 8px; font-size: 13px; }
            QListWidget::item { border-radius: 10px; padding: 6px; }
            QListWidget::item:selected { background: #1e3a8a; border: 1px solid #38bdf8; color: #ffffff; }
            QListWidget::item:hover { background: #162036; }
        """)

        root = QVBoxLayout(self); root.setContentsMargins(12, 10, 12, 10); root.setSpacing(10)

        # Top Navigation & Action Toolbar
        tb = QHBoxLayout(); tb.setSpacing(6)
        for lbl, fn in (
            ("◀", self.go_back),
            ("▲", self.go_up),
            ("↻", self.refresh),
            ("＋ Folder", self.new_folder),
            ("📋 Copy", lambda: self.copy_item(False)),
            ("✂ Cut", lambda: self.copy_item(True)),
            ("📥 Paste", self.paste_item),
            ("✏ Rename", self.rename_item),
            ("🗜 Zip", self.zip_item),
            ("📥 Downloads", lambda: self.go(os.path.expanduser("~/Downloads"))),
            ("🖼 Wallpapers", lambda: self.go(os.path.expanduser("~/ZocoOS-Home/Pictures/Wallpapers"))),
            ("🖼 Set Wallpaper", self.set_sel_wallpaper),
            ("🗑 Trash", self.delete_item),
        ):
            b = QPushButton(lbl); b.clicked.connect(fn); tb.addWidget(b)

        self.view_btn = QPushButton("☰ List"); self.view_btn.clicked.connect(self.toggle_view)
        tb.addWidget(self.view_btn)
        root.addLayout(tb)

        # Path & Search Bar
        pbar = QHBoxLayout(); pbar.setSpacing(8)
        self.path_inp = QLineEdit(self.cur); self.path_inp.returnPressed.connect(lambda: self.go(self.path_inp.text()))
        self.search_inp = QLineEdit(); self.search_inp.setFixedWidth(250); self.search_inp.setPlaceholderText("🔍 Search current folder...")
        self.search_inp.textChanged.connect(self.refresh)
        pbar.addWidget(self.path_inp, 1); pbar.addWidget(self.search_inp)
        root.addLayout(pbar)

        # Main 3-Column Splitter (Places Sidebar | File Grid/List | Live Preview)
        split = QSplitter(Qt.Orientation.Horizontal)

        side = QFrame(); side.setObjectName("SideBar"); side.setFixedWidth(205)
        sl = QVBoxLayout(side); sl.setContentsMargins(10, 12, 10, 12); sl.setSpacing(4)
        hdr = QLabel("PLACES"); hdr.setStyleSheet("color:#38bdf8;font-size:11px;font-weight:bold;padding-left:8px;")
        sl.addWidget(hdr)

        places = (
            ("🏠  Home", self.home),
            ("🖥  Desktop", os.path.join(self.zhome, "Desktop")),
            ("📥  Downloads", os.path.join(self.home, "Downloads")),
            ("📄  Documents", os.path.join(self.zhome, "Documents")),
            ("🖼  Pictures", os.path.join(self.zhome, "Pictures")),
            ("🗑  Trash", os.path.join(self.zhome, ".Trash")),
            ("💾  File System (/)", "/"),
        )
        for nm, p in places:
            os.makedirs(p, exist_ok=True) if p.startswith(self.home) else None
            pb = QPushButton(nm); pb.setObjectName("PlaceBtn")
            pb.clicked.connect(lambda _, path=p: self.go(path))
            sl.addWidget(pb)
        sl.addStretch()
        split.addWidget(side)

        self.lst = QListWidget()
        self.lst.itemDoubleClicked.connect(self.open_item)
        self.lst.currentItemChanged.connect(self.update_preview)
        split.addWidget(self.lst)

        prev_box = QFrame(); prev_box.setObjectName("PreviewBox"); prev_box.setFixedWidth(290)
        pl = QVBoxLayout(prev_box); pl.setContentsMargins(12, 12, 12, 12); pl.setSpacing(8)
        phdr = QLabel("PREVIEW & DETAILS"); phdr.setStyleSheet("color:#38bdf8;font-size:11px;font-weight:bold;")
        self.prev_img = QLabel("Select a file to preview"); self.prev_img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.prev_img.setMinimumHeight(180); self.prev_img.setStyleSheet("background:#05080f;border-radius:10px;color:#64748b;")
        self.prev_txt = QTextEdit(); self.prev_txt.setReadOnly(True); self.prev_txt.hide()
        self.prev_txt.setStyleSheet("background:#05080f;color:#cbd5e1;border:none;border-radius:10px;font-size:11px;")
        self.prev_meta = QLabel(""); self.prev_meta.setWordWrap(True); self.prev_meta.setStyleSheet("color:#94a3b8;font-size:12px;")
        pl.addWidget(phdr); pl.addWidget(self.prev_img); pl.addWidget(self.prev_txt, 1); pl.addWidget(self.prev_meta); pl.addStretch()
        split.addWidget(prev_box)

        split.setStretchFactor(1, 1)
        root.addWidget(split, 1)

        self.status = QLabel("Ready"); self.status.setStyleSheet("color:#94a3b8;font-size:12px;")
        root.addWidget(self.status)

        self.apply_view_mode()
        self.refresh()

    def apply_view_mode(self):
        if self.grid_mode:
            self.lst.setViewMode(QListWidget.ViewMode.IconMode)
            self.lst.setIconSize(QSize(54, 54))
            self.lst.setGridSize(QSize(116, 102))
            self.lst.setResizeMode(QListWidget.ResizeMode.Adjust)
            self.lst.setWordWrap(True)
            self.view_btn.setText("☰ List")
        else:
            self.lst.setViewMode(QListWidget.ViewMode.ListMode)
            self.lst.setIconSize(QSize(26, 26))
            self.lst.setGridSize(QSize())
            self.view_btn.setText("⊞ Grid")

    def toggle_view(self):
        self.grid_mode = not self.grid_mode
        self.apply_view_mode()
        self.refresh()

    def go(self, path, push_hist=True):
        p = os.path.expanduser(path.strip())
        if os.path.isdir(p):
            if push_hist and self.cur != p:
                self.history.append(self.cur)
            self.cur = p
            self.path_inp.setText(self.cur)
            self.search_inp.clear()
            self.refresh()

    def go_back(self):
        if self.history:
            self.go(self.history.pop(), push_hist=False)

    def go_up(self):
        parent = os.path.dirname(self.cur)
        if parent and parent != self.cur:
            self.go(parent)

    def refresh(self):
        self.lst.clear()
        q = self.search_inp.text().lower().strip()
        try:
            entries = os.listdir(self.cur)
        except Exception as e:
            self.status.setText(f"Error: {e}"); return

        dirs = sorted([e for e in entries if not e.startswith(".") and os.path.isdir(os.path.join(self.cur, e))], key=str.lower)
        files = sorted([e for e in entries if not e.startswith(".") and not os.path.isdir(os.path.join(self.cur, e))], key=str.lower)

        count = 0
        for name in dirs + files:
            if q and q not in name.lower(): continue
            fp = os.path.join(self.cur, name)
            is_d = os.path.isdir(fp)
            if is_d:
                ico = QIcon.fromTheme("folder")
            elif name.lower().endswith(IMG_EXTS):
                ico = QIcon(fp)
            else:
                ico = QIcon.fromTheme("text-x-generic")
            it = QListWidgetItem(ico, name)
            it.setData(Qt.ItemDataRole.UserRole, fp)
            self.lst.addItem(it)
            count += 1
        self.status.setText(f"{count} items   •   {self.cur}")

    def update_preview(self, cur, _prev):
        self.prev_txt.hide(); self.prev_img.show()
        if not cur:
            self.prev_img.setText("Select a file"); self.prev_meta.setText(""); return
        fp = cur.data(Qt.ItemDataRole.UserRole)
        if not fp or not os.path.exists(fp): return
        st = os.stat(fp)
        sz = f"{st.st_size / 1024:.1f} KB" if st.st_size < 1048576 else f"{st.st_size / 1048576:.2f} MB"
        if os.path.isdir(fp):
            n = len(os.listdir(fp))
            self.prev_img.setPixmap(QIcon.fromTheme("folder").pixmap(72, 72))
            self.prev_meta.setText(f"Folder: {os.path.basename(fp)}\nContains: {n} items")
        elif fp.lower().endswith(IMG_EXTS):
            pix = QPixmap(fp)
            if not pix.isNull():
                self.prev_img.setPixmap(pix.scaled(256, 190, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                self.prev_meta.setText(f"{os.path.basename(fp)}\nResolution: {pix.width()}×{pix.height()}\nSize: {sz}")
        elif fp.lower().endswith((".py", ".txt", ".md", ".sh", ".json", ".xml", ".csv", ".html", ".css")):
            self.prev_img.hide(); self.prev_txt.show()
            try:
                self.prev_txt.setPlainText(open(fp, errors="ignore").read(2500))
            except Exception:
                self.prev_txt.setPlainText("")
            self.prev_meta.setText(f"{os.path.basename(fp)}   •   {sz}")
        else:
            self.prev_img.setPixmap(QIcon.fromTheme("text-x-generic").pixmap(64, 64))
            self.prev_meta.setText(f"{os.path.basename(fp)}\nSize: {sz}")

    def open_item(self, it):
        fp = it.data(Qt.ItemDataRole.UserRole)
        if not fp: return
        if os.path.isdir(fp):
            self.go(fp)
        elif fp.lower().endswith(IMG_EXTS):
            subprocess.Popen(["python3", os.path.expanduser("~/ZocoOS-UI/zoco_photos.py"), fp])
        elif fp.lower().endswith(".zip"):
            out = os.path.join(self.cur, os.path.splitext(os.path.basename(fp)).pop(0))
            with zipfile.ZipFile(fp, "r") as z: z.extractall(out)
            self.refresh()
        else:
            subprocess.Popen(["xdg-open", fp])

    def new_folder(self):
        nm, ok = QInputDialog.getText(self, "New Folder", "Folder name:")
        if ok and nm.strip():
            os.makedirs(os.path.join(self.cur, nm.strip()), exist_ok=True)
            self.refresh()

    def copy_item(self, cut=False):
        it = self.lst.currentItem()
        if it:
            self.clip_path = it.data(Qt.ItemDataRole.UserRole)
            self.clip_cut = cut
            self.status.setText(f"{'Cut' if cut else 'Copied'}: {os.path.basename(self.clip_path)}")

    def paste_item(self):
        if not self.clip_path or not os.path.exists(self.clip_path): return
        dst = os.path.join(self.cur, os.path.basename(self.clip_path))
        if self.clip_cut:
            shutil.move(self.clip_path, dst); self.clip_path = ""
        elif os.path.isdir(self.clip_path):
            shutil.copytree(self.clip_path, dst, dirs_exist_ok=True)
        else:
            shutil.copy2(self.clip_path, dst)
        self.refresh()

    def rename_item(self):
        it = self.lst.currentItem()
        if not it: return
        fp = it.data(Qt.ItemDataRole.UserRole)
        nm, ok = QInputDialog.getText(self, "Rename", "New name:", text=os.path.basename(fp))
        if ok and nm.strip():
            os.rename(fp, os.path.join(self.cur, nm.strip()))
            self.refresh()

    def zip_item(self):
        it = self.lst.currentItem()
        if not it: return
        fp = it.data(Qt.ItemDataRole.UserRole)
        base = fp + ".zip"
        if os.path.isdir(fp):
            shutil.make_archive(fp, "zip", fp)
        else:
            with zipfile.ZipFile(base, "w", zipfile.ZIP_DEFLATED) as z: z.write(fp, os.path.basename(fp))
        self.refresh()

    def set_sel_wallpaper(self):
        it = self.lst.currentItem()
        if not it: return
        fp = it.data(Qt.ItemDataRole.UserRole)
        if not fp or not fp.lower().endswith(IMG_EXTS):
            QMessageBox.warning(self, "Select Image", "Please select a .jpg, .png, or .webp image first."); return
        wp_dir = os.path.join(self.zhome, "Pictures", "Wallpapers")
        os.makedirs(wp_dir, exist_ok=True)
        dst = os.path.join(wp_dir, os.path.basename(fp))
        if os.path.abspath(fp) != os.path.abspath(dst): shutil.copy2(fp, dst)
        open(os.path.join(self.home, "ZocoOS-UI", "wallpaper.txt"), "w").write(dst)
        subprocess.Popen(["feh", "--bg-fill", dst], stderr=subprocess.DEVNULL)
        subprocess.Popen("pkill -f zoco_qt_desktop.py", shell=True)
        QMessageBox.information(self, "Wallpaper Applied", f"'{os.path.basename(fp)}' is now your desktop wallpaper!")

    def delete_item(self):
        it = self.lst.currentItem()
        if not it: return
        fp = it.data(Qt.ItemDataRole.UserRole)
        trash = os.path.join(self.zhome, ".Trash")
        os.makedirs(trash, exist_ok=True)
        shutil.move(fp, os.path.join(trash, os.path.basename(fp)))
        self.refresh()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    target = ""
    for a in sys.argv[1:]:
        if a != "files" and os.path.isdir(a): target = a
    w = ZocoFilesPro(target); w.show(); sys.exit(app.exec())
