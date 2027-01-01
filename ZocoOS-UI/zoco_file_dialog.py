import os
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QListWidget, QListWidgetItem, QLineEdit, QFrame)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon, QPixmap

class ZocoFileDialog(QDialog):
    def __init__(self, parent=None, title="Select File", start_dir="", exts=None, save_mode=False, default_name=""):
        super().__init__(parent)
        self.exts = tuple(e.lower() for e in exts) if exts else ()
        self.save_mode = save_mode
        self.selected_path = ""
        self.cur_dir = start_dir if (start_dir and os.path.isdir(start_dir)) else os.path.expanduser("~/Downloads")

        self.setWindowTitle(title)
        self.resize(880, 560)
        self.setStyleSheet("""
            QDialog { background: #070b14; color: #f8fafc; border: 1px solid #38bdf8; border-radius: 16px; font-family: Sans; }
            QPushButton { background: #0f172a; color: #38bdf8; border: 1px solid #1e293b; border-radius: 10px; padding: 7px 14px; font-weight: bold; font-size: 12px; }
            QPushButton:hover { background: #0284c7; color: #ffffff; border: 1px solid #38bdf8; }
            QLineEdit { background: #0b1120; color: #f8fafc; border: 1px solid #334155; border-radius: 10px; padding: 7px 12px; font-size: 13px; }
            QListWidget { background: #0b1120; border: 1px solid #1e293b; border-radius: 12px; padding: 8px; font-size: 13px; }
            QListWidget::item { background: #0f172a; border: 1px solid #1e293b; border-radius: 10px; padding: 8px; margin: 4px; color: #e2e8f0; }
            QListWidget::item:selected { background: #172554; border: 2px solid #38bdf8; color: #ffffff; font-weight: bold; }
        """)

        l = QVBoxLayout(self); l.setContentsMargins(14, 12, 14, 12); l.setSpacing(10)

        # Top Places & Filter Badge
        top = QHBoxLayout(); top.setSpacing(6)
        for lbl, p in (
            ("📥 Downloads", os.path.expanduser("~/Downloads")),
            ("🖼 Wallpapers", os.path.expanduser("~/ZocoOS-Home/Pictures/Wallpapers")),
            ("📸 Screenshots", os.path.expanduser("~/ZocoOS-Home/Pictures/Screenshots")),
            ("📄 Documents", os.path.expanduser("~/ZocoOS-Home/Documents")),
            ("🏠 Home", os.path.expanduser("~")),
        ):
            b = QPushButton(lbl)
            b.clicked.connect(lambda _, path=p: self.load_dir(path))
            top.addWidget(b)
        top.addStretch()
        filt_txt = "Filter: " + (", ".join(self.exts) if self.exts else "All Files")
        flbl = QLabel(filt_txt); flbl.setStyleSheet("color:#38bdf8;font-size:11px;font-weight:bold;")
        top.addWidget(flbl)
        l.addLayout(top)

        # File Grid (Only shows matching extensions + folders!)
        self.lst = QListWidget()
        self.lst.setViewMode(QListWidget.ViewMode.IconMode)
        self.lst.setIconSize(QSize(96, 68))
        self.lst.setGridSize(QSize(156, 118))
        self.lst.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.lst.setWordWrap(True)
        self.lst.itemClicked.connect(self.on_click)
        self.lst.itemDoubleClicked.connect(self.on_dbl)
        l.addWidget(self.lst, 1)

        # Bottom Filename & Action Bar
        bot = QHBoxLayout(); bot.setSpacing(8)
        self.name_inp = QLineEdit(default_name)
        self.name_inp.setPlaceholderText("Selected file name...")
        ok_b = QPushButton("⚡ Save" if save_mode else "⚡ Open")
        ok_b.setStyleSheet("background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #0284c7,stop:1 #6366f1);color:white;border:none;border-radius:10px;padding:8px 20px;font-weight:bold;")
        ok_b.clicked.connect(self.confirm)
        cancel_b = QPushButton("✕ Cancel"); cancel_b.clicked.connect(self.reject)
        bot.addWidget(self.name_inp, 1); bot.addWidget(ok_b); bot.addWidget(cancel_b)
        l.addLayout(bot)

        self.load_dir(self.cur_dir)

    def load_dir(self, d):
        if not os.path.isdir(d):
            os.makedirs(d, exist_ok=True)
        self.cur_dir = d
        self.lst.clear()
        for entry in sorted(os.listdir(d), key=str.lower):
            if entry.startswith("."): continue
            fp = os.path.join(d, entry)
            if os.path.isdir(fp):
                it = QListWidgetItem(QIcon.fromTheme("folder"), entry)
                it.setData(Qt.ItemDataRole.UserRole, fp)
                self.lst.addItem(it)
            elif not self.exts or entry.lower().endswith(self.exts):
                ico = QIcon(fp) if entry.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif")) else QIcon.fromTheme("text-x-generic")
                it = QListWidgetItem(ico, entry)
                it.setData(Qt.ItemDataRole.UserRole, fp)
                self.lst.addItem(it)

    def on_click(self, it):
        fp = it.data(Qt.ItemDataRole.UserRole)
        if fp and os.path.isfile(fp):
            self.name_inp.setText(os.path.basename(fp))

    def on_dbl(self, it):
        fp = it.data(Qt.ItemDataRole.UserRole)
        if not fp: return
        if os.path.isdir(fp):
            self.load_dir(fp)
        else:
            self.selected_path = fp
            self.accept()

    def confirm(self):
        nm = self.name_inp.text().strip()
        if not nm: return
        fp = nm if os.path.isabs(nm) else os.path.join(self.cur_dir, nm)
        if self.save_mode or os.path.isfile(fp):
            self.selected_path = fp
            self.accept()

def get_dark_open_file(parent=None, title="Select Image", start_dir="", exts=(".png", ".jpg", ".jpeg", ".webp", ".bmp")):
    dlg = ZocoFileDialog(parent, title, start_dir, exts=exts, save_mode=False)
    return dlg.selected_path if dlg.exec() else ""

def get_dark_save_file(parent=None, title="Save File", start_dir="", default_name="Capture.png", exts=(".png", ".jpg")):
    dlg = ZocoFileDialog(parent, title, start_dir, exts=exts, save_mode=True, default_name=default_name)
    return dlg.selected_path if dlg.exec() else ""

import re as _re
from PyQt6.QtWidgets import QFileDialog as _QFD

def _parse_exts(filt):
    if not filt: return ()
    found = _re.findall(r'\*(\.[a-zA-Z0-9]+)', filt)
    return tuple(e.lower() for e in found)

def _patched_open(parent=None, caption="Open File", directory="", filter="", initialFilter="", options=None):
    exts = _parse_exts(filter)
    p = get_dark_open_file(parent, caption or "Open File", directory, exts=exts)
    return (p, filter)

def _patched_save(parent=None, caption="Save File", directory="", filter="", initialFilter="", options=None):
    exts = _parse_exts(filter)
    d = os.path.dirname(directory) if directory and not os.path.isdir(directory) else directory
    nm = os.path.basename(directory) if directory and not os.path.isdir(directory) else ""
    p = get_dark_save_file(parent, caption or "Save File", d, default_name=nm, exts=exts)
    return (p, filter)

_QFD.getOpenFileName = staticmethod(_patched_open)
_QFD.getSaveFileName = staticmethod(_patched_save)
