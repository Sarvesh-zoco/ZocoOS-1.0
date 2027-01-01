from zoco_win_kit import wrap_zoco_window
import sys, os, shutil, time, subprocess
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel,
                             QFrame, QListWidget, QListWidgetItem, QTextEdit, QInputDialog, QMenu, QLineEdit, QMessageBox)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon, QPixmap

BASE, HOME = os.path.expanduser("~/ZocoOS-UI"), os.path.expanduser("~/ZocoOS-Home")
QSS = """
QWidget { background: #0d0f14; color: #f8fafc; font-family: Sans; }
QFrame#Side { background: #13161f; border-right: 1px solid #232938; }
QFrame#Prev { background: #13161f; border-left: 1px solid #232938; }
QPushButton { background: #1e2330; border: 1px solid #2e3440; border-radius: 10px; padding: 6px 12px; font-weight: bold; }
QPushButton:hover { border: 1px solid #38bdf8; background: #262d3d; }
QLineEdit { background: #151923; border: 1px solid #2e3440; border-radius: 10px; padding: 6px 10px; color: #f8fafc; }
QListWidget, QTextEdit { background: #12151e; border: 1px solid #232938; border-radius: 14px; padding: 8px; }
"""

class ZocoFiles(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowTitle("ZocoOS Files Pro"); self.resize(1040, 600); self.setStyleSheet(QSS)
        self.cur, self.hist, self.fwd, self.clip, self.is_grid = HOME, [], [], None, True
        lay = QHBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(0)

        side = QFrame(); side.setObjectName("Side"); side.setFixedWidth(195); sl = QVBoxLayout(side); sl.setContentsMargins(10, 12, 10, 12)
        for p in ["", "Desktop", "Documents", "Downloads", "Music", "Pictures", "Projects", "Videos"]:
            b = QPushButton(f"📁  {p or 'Zoco Home'}"); b.setStyleSheet("text-align: left;"); t = os.path.join(HOME, p) if p else HOME
            os.makedirs(t, exist_ok=True); b.clicked.connect(lambda _, d=t: self.nav(d)); sl.addWidget(b)
        for r in ("/media/sarvam", "/run/media/sarvam", "/media/user"):
            if os.path.isdir(r):
                for u in os.listdir(r):
                    ub = QPushButton(f"💾  {u}"); ub.setStyleSheet("text-align:left;color:#38bdf8;"); ub.clicked.connect(lambda _, p=os.path.join(r, u): self.nav(p)); sl.addWidget(ub)
        sl.addStretch(); lay.addWidget(side)

        mid = QVBoxLayout(); mid.setContentsMargins(12, 10, 12, 10); mid.setSpacing(8)
        tbar = QHBoxLayout()
        for lbl, fn in [("⬅", self.go_back), ("➡", self.go_fwd), ("⬆", self.go_up), ("＋ Folder", self.new_folder), ("📄 File", self.new_file)]:
            b = QPushButton(lbl); b.clicked.connect(fn); tbar.addWidget(b)
        self.vbtn = QPushButton("☰ List"); self.vbtn.clicked.connect(self.toggle_view); tbar.addWidget(self.vbtn)
        self.srch = QLineEdit(); self.srch.setPlaceholderText("🔍 Filter files..."); self.srch.textChanged.connect(lambda _: self.load_dir(self.cur, False))
        tbar.addWidget(self.srch, 1); mid.addLayout(tbar)

        self.path_lbl = QLabel(); self.path_lbl.setStyleSheet("color:#38bdf8;font-weight:bold;padding:2px 4px;"); mid.addWidget(self.path_lbl)
        self.grid = QListWidget(); self.grid.setViewMode(QListWidget.ViewMode.IconMode); self.grid.setIconSize(QSize(46, 46)); self.grid.setGridSize(QSize(112, 94))
        self.grid.itemClicked.connect(self.preview_item); self.grid.itemDoubleClicked.connect(self.open_item)
        self.grid.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu); self.grid.customContextMenuRequested.connect(self.ctx)
        mid.addWidget(self.grid, 1)
        self.stat = QLabel("Ready"); self.stat.setStyleSheet("color:#94a3b8;font-size:11px;"); mid.addWidget(self.stat)
        lay.addLayout(mid, 1)

        prev = QFrame(); prev.setObjectName("Prev"); prev.setFixedWidth(250); pl = QVBoxLayout(prev); pl.setContentsMargins(12, 12, 12, 12)
        phdr = QLabel("👁 Quick Preview"); phdr.setStyleSheet("color:#38bdf8;font-weight:bold;font-size:13px;"); pl.addWidget(phdr)
        self.pimg = QLabel("Select a file to preview"); self.pimg.setAlignment(Qt.AlignmentFlag.AlignCenter); self.pimg.setFixedHeight(160)
        self.pimg.setStyleSheet("background:#12151e;border:1px solid #232938;border-radius:12px;color:#64748b;"); pl.addWidget(self.pimg)
        self.ptxt = QTextEdit(); self.ptxt.setReadOnly(True); self.ptxt.setStyleSheet("font-family:Monospace;font-size:11px;"); pl.addWidget(self.ptxt, 1)
        self.pmeta = QLabel(""); self.pmeta.setStyleSheet("color:#94a3b8;font-size:11px;"); pl.addWidget(self.pmeta)
        lay.addWidget(prev)
        self.load_dir(HOME, False)

    def nav(self, d):
        if d != self.cur: self.hist.append(self.cur); self.fwd.clear()
        self.load_dir(d, False)

    def go_back(self):
        if self.hist: self.fwd.append(self.cur); self.load_dir(self.hist.pop(), False)

    def go_fwd(self):
        if self.fwd: self.hist.append(self.cur); self.load_dir(self.fwd.pop(), False)

    def go_up(self):
        p = os.path.dirname(self.cur)
        if p.startswith(HOME) or p.startswith(("/media", "/run/media")): self.nav(p)

    def toggle_view(self):
        self.is_grid = not self.is_grid
        self.grid.setViewMode(QListWidget.ViewMode.IconMode if self.is_grid else QListWidget.ViewMode.ListMode)
        self.grid.setGridSize(QSize(112, 94) if self.is_grid else QSize())
        self.vbtn.setText("☰ List" if self.is_grid else "⊞ Grid")

    def load_dir(self, d, _=True):
        if not os.path.isdir(d) or not (os.path.abspath(d).startswith(HOME) or os.path.abspath(d).startswith(("/media", "/run/media"))): return
        self.cur = d; self.path_lbl.setText(f"📂  {d.replace(HOME, 'Zoco Home')}"); self.grid.clear()
        q = self.srch.text().lower().strip(); count = 0
        for f in sorted(os.listdir(d), key=lambda x: (not os.path.isdir(os.path.join(d, x)), x.lower())):
            if f.startswith(".") or (q and q not in f.lower()): continue
            fp = os.path.join(d, f); is_d = os.path.isdir(fp)
            it = QListWidgetItem(QIcon.fromTheme("folder" if is_d else "text-x-generic"), f)
            it.setData(Qt.ItemDataRole.UserRole, fp); self.grid.addItem(it); count += 1
        self.stat.setText(f"{count} items  •  Free space: {shutil.disk_usage(d).free // (1024**3)} GB")

    def preview_item(self, it):
        fp = it.data(Qt.ItemDataRole.UserRole); st = os.stat(fp)
        self.pmeta.setText(f"Size: {st.st_size:,} bytes\nModified: {time.strftime('%b %d, %I:%M %p', time.localtime(st.st_mtime))}")
        if os.path.isdir(fp):
            self.pimg.setPixmap(QPixmap()); self.pimg.setText("📁 Folder"); self.ptxt.setPlainText(f"{len(os.listdir(fp))} items inside")
        elif fp.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            self.pimg.setPixmap(QPixmap(fp).scaled(220, 150, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            self.ptxt.setPlainText(os.path.basename(fp))
        else:
            self.pimg.setPixmap(QPixmap()); self.pimg.setText("📄 Document / Code")
            try: self.ptxt.setPlainText(open(fp, errors="ignore").read(2500))
            except Exception: self.ptxt.setPlainText("Binary file")

    def open_item(self, it):
        fp = it.data(Qt.ItemDataRole.UserRole)
        if os.path.isdir(fp): self.nav(fp)
        elif fp.lower().endswith((".html", ".doc", ".docx")): subprocess.Popen(["python3", f"{BASE}/zoco_word_pro.py", fp])
        elif fp.lower().endswith((".csv", ".xls", ".xlsx")): subprocess.Popen(["python3", f"{BASE}/zoco_excel_pro.py", fp])
        elif fp.lower().endswith((".mp4", ".mkv", ".mp3", ".wav")): subprocess.Popen(["python3", f"{BASE}/zoco_media_ai.py", "media", fp])
        else: subprocess.Popen(["python3", f"{BASE}/zoco_apps_qt.py", "studio", fp])

    def new_folder(self):
        nm, ok = QInputDialog.getText(self, "New Folder", "Folder name:")
        if ok and nm.strip(): os.makedirs(os.path.join(self.cur, nm.strip()), exist_ok=True); self.load_dir(self.cur, False)

    def new_file(self):
        nm, ok = QInputDialog.getText(self, "New File", "Filename (e.g. notes.txt):")
        if ok and nm.strip(): open(os.path.join(self.cur, nm.strip()), "w").close(); self.load_dir(self.cur, False)

    def ctx(self, pos):
        m = QMenu(self); it = self.grid.itemAt(pos); fp = it.data(Qt.ItemDataRole.UserRole) if it else None
        m.addAction("＋ New Folder", self.new_folder); m.addAction("📄 New File", self.new_file)
        if self.clip and os.path.exists(self.clip):
            m.addAction(f"📌 Paste '{os.path.basename(self.clip)}'", self.paste_item)
        if fp:
            m.addSeparator()
            m.addAction("📋 Copy", lambda: setattr(self, "clip", fp))
            m.addAction("✏️ Rename", lambda: self.rename_item(fp))
            if fp.lower().endswith((".jpg", ".jpeg", ".png")):
                m.addAction("🖼 Set as Wallpaper", lambda: open(f"{BASE}/wallpaper.txt", "w").write(fp))
            if not any(k in fp for k in ("ZocoOS-UI", "zoco_word", "zoco_excel", "zoco_ppt", "zoco_office", "zoco_ai", "zoco_media_ai", "Zoco Word", "Zoco Excel", "Zoco PowerPoint", "ZocoOS AI")): m.addAction("🗑 Delete", lambda: (subprocess.run(["rm", "-rf", fp]), self.load_dir(self.cur, False)))
        m.exec(self.grid.mapToGlobal(pos))

    def rename_item(self, fp):
        nm, ok = QInputDialog.getText(self, "Rename", "New name:", text=os.path.basename(fp))
        if ok and nm.strip(): os.rename(fp, os.path.join(os.path.dirname(fp), nm.strip())); self.load_dir(self.cur, False)

    def paste_item(self):
        dst = os.path.join(self.cur, os.path.basename(self.clip))
        if os.path.isdir(self.clip): shutil.copytree(self.clip, dst, dirs_exist_ok=True)
        else: shutil.copy2(self.clip, dst)
        self.load_dir(self.cur, False)

class ZocoStudio(QWidget):
    def __init__(self, fp=""):
        super().__init__(); self.setWindowTitle("ZocoOS Code Studio"); self.resize(820, 560); self.setStyleSheet(QSS); self.fp = fp
        lay = QVBoxLayout(self); top = QHBoxLayout(); run_b = QPushButton("▶  Run Python"); run_b.setStyleSheet("background: #059669;")
        save_b = QPushButton("💾  Save"); top.addWidget(run_b); top.addWidget(save_b); top.addStretch(); lay.addLayout(top)
        self.ed = QTextEdit(); self.ed.setStyleSheet("font-family: Monospace; font-size: 13px;")
        if fp and os.path.isfile(fp): self.ed.setPlainText(open(fp).read())
        self.out = QTextEdit(); self.out.setReadOnly(True); self.out.setFixedHeight(140); self.out.setStyleSheet("color: #4ade80; font-family: Monospace;")
        lay.addWidget(self.ed); lay.addWidget(self.out)
        save_b.clicked.connect(self.save); run_b.clicked.connect(self.run_code)

    def save(self):
        if not self.fp: self.fp = os.path.join(HOME, "Projects", QInputDialog.getText(self, "Save", "Filename (e.g. test.py):")[0] or "script.py")
        open(self.fp, "w").write(self.ed.toPlainText()); self.out.setPlainText(f"Saved: {self.fp}")

    def run_code(self):
        self.save(); self.out.setPlainText(subprocess.getoutput(f"python3 '{self.fp}'"))

app = QApplication(sys.argv); w = ZocoStudio(sys.argv[2] if len(sys.argv)>2 else "") if len(sys.argv)>1 and sys.argv[1]=="studio" else ZocoFiles(); shell = wrap_zoco_window(w, w.windowTitle()); sys.exit(app.exec())
