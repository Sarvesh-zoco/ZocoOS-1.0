import sys, os, json, time, shutil, subprocess
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QListWidget, QListWidgetItem, QMessageBox,
                             QTableWidget, QTableWidgetItem, QHeaderView)
from PyQt6.QtCore import Qt, QTimer

UI_DIR = os.path.expanduser("~/ZocoOS-UI")
CLIP_DB = os.path.join(UI_DIR, "clipboard_history.json")
SHOT_DIR = os.path.expanduser("~/ZocoOS-Home/Pictures/Screenshots")
TRASH_DIR = os.path.expanduser("~/ZocoOS-Home/.Trash")
os.makedirs(SHOT_DIR, exist_ok=True)
os.makedirs(TRASH_DIR, exist_ok=True)

STYLE = """
    QWidget { background: #090d16; color: #f8fafc; font-family: Sans; }
    QPushButton { background: #1e293b; color: #38bdf8; border: 1px solid #334155; border-radius: 10px; padding: 7px 14px; font-weight: bold; }
    QPushButton:hover { background: #2563eb; color: white; border: 1px solid #38bdf8; }
    QListWidget, QTableWidget { background: #0f172a; border: 1px solid #1e293b; border-radius: 12px; padding: 6px; font-size: 12px; }
    QHeaderView::section { background: #1e293b; color: #38bdf8; padding: 6px; border: none; font-weight: bold; }
"""

class ZocoTaskManager(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ZocoOS Task Manager (Ctrl+Shift+Esc)")
        self.resize(680, 480)
        self.setStyleSheet(STYLE)
        l = QVBoxLayout(self); l.setContentsMargins(16, 14, 16, 14); l.setSpacing(10)

        top = QHBoxLayout()
        hdr = QLabel("⚡  ZOCO TASK MANAGER  //  ACTIVE PROCESSES")
        hdr.setStyleSheet("color:#38bdf8;font-size:14px;font-weight:bold;")
        self.stat = QLabel("")
        self.stat.setStyleSheet("color:#34d399;font-size:12px;font-weight:bold;")
        top.addWidget(hdr); top.addStretch(); top.addWidget(self.stat); l.addLayout(top)

        self.tbl = QTableWidget(0, 4)
        self.tbl.setHorizontalHeaderLabels(["PID", "Process / Application", "CPU %", "RAM %"])
        self.tbl.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tbl.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        l.addWidget(self.tbl, 1)

        brow = QHBoxLayout()
        ref_b = QPushButton("🔄 Refresh"); ref_b.clicked.connect(self.refresh)
        end_b = QPushButton("✖ End Task"); end_b.setStyleSheet("background:#dc2626;color:white;border:none;")
        end_b.clicked.connect(self.kill_sel)
        brow.addWidget(ref_b); brow.addStretch(); brow.addWidget(end_b); l.addLayout(brow)

        self.refresh()
        tm = QTimer(self); tm.timeout.connect(self.refresh); tm.start(2500)

    def refresh(self):
        load = open("/proc/loadavg").read().split().pop(0) if os.path.exists("/proc/loadavg") else "0.1"
        self.stat.setText(f"System Load: {load}")
        raw = subprocess.getoutput("ps -eo pid,comm,%cpu,%mem --sort=-%mem | head -n 26")
        lines = raw.splitlines()[1:]
        self.tbl.setRowCount(len(lines))
        for r, ln in enumerate(lines):
            parts = ln.split(None, 3)
            for c, val in enumerate(parts):
                self.tbl.setItem(r, c, QTableWidgetItem(val))

    def kill_sel(self):
        r = self.tbl.currentRow()
        if r < 0: return
        pid = self.tbl.item(r, 0).text()
        name = self.tbl.item(r, 1).text()
        subprocess.run(["kill", "-9", pid], stderr=subprocess.DEVNULL)
        subprocess.Popen(["notify-send", "Task Manager", f"Ended task: {name} (PID {pid})"])
        self.refresh()

class ZocoClipboardPopup(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Clipboard History (Win+V)")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.resize(420, 380)
        self.setStyleSheet(STYLE)
        l = QVBoxLayout(self); l.setContentsMargins(14, 12, 14, 12); l.setSpacing(8)
        top = QHBoxLayout()
        hdr = QLabel("📋  CLIPBOARD HISTORY  (Click to Copy)")
        hdr.setStyleSheet("color:#fbbf24;font-size:12px;font-weight:bold;")
        cls_b = QPushButton("✕"); cls_b.setFixedWidth(32); cls_b.clicked.connect(self.close)
        top.addWidget(hdr); top.addStretch(); top.addWidget(cls_b); l.addLayout(top)

        self.lst = QListWidget()
        items = json.load(open(CLIP_DB)) if os.path.isfile(CLIP_DB) else list()
        for txt in items:
            it = QListWidgetItem(txt.replace("\n", " ")[:90])
            it.setData(Qt.ItemDataRole.UserRole, txt)
            self.lst.addItem(it)
        if self.lst.count() == 0:
            self.lst.addItem("Clipboard history is empty — copy any text first!")
        self.lst.itemClicked.connect(self.pick_clip)
        l.addWidget(self.lst, 1)

    def pick_clip(self, it):
        txt = it.data(Qt.ItemDataRole.UserRole)
        if txt:
            QApplication.clipboard().setText(txt)
            subprocess.Popen(["notify-send", "Clipboard Vault", "Copied item back to clipboard!"])
        self.close()

class ZocoRecycleBin(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ZocoOS Recycle Bin")
        self.resize(560, 420)
        self.setStyleSheet(STYLE)
        l = QVBoxLayout(self); l.setContentsMargins(16, 14, 16, 14); l.setSpacing(10)
        hdr = QLabel("🗑  RECYCLE BIN  (~/ZocoOS-Home/.Trash)")
        hdr.setStyleSheet("color:#38bdf8;font-size:14px;font-weight:bold;")
        l.addWidget(hdr)

        self.lst = QListWidget(); l.addWidget(self.lst, 1)
        brow = QHBoxLayout()
        res_b = QPushButton("♻ Restore to Desktop"); res_b.clicked.connect(self.restore_item)
        emp_b = QPushButton("🔥 Empty Recycle Bin"); emp_b.setStyleSheet("background:#dc2626;color:white;border:none;")
        emp_b.clicked.connect(self.empty_bin)
        brow.addWidget(res_b); brow.addStretch(); brow.addWidget(emp_b); l.addLayout(brow)
        self.reload()

    def reload(self):
        self.lst.clear()
        for fn in sorted(os.listdir(TRASH_DIR)):
            self.lst.addItem(fn)
        if self.lst.count() == 0:
            self.lst.addItem("Recycle Bin is empty")

    def restore_item(self):
        it = self.lst.currentItem()
        if not it or it.text() == "Recycle Bin is empty": return
        src = os.path.join(TRASH_DIR, it.text())
        dst = os.path.expanduser(f"~/ZocoOS-Home/Desktop/{it.text()}")
        if os.path.exists(src):
            shutil.move(src, dst)
            subprocess.Popen(["notify-send", "Recycle Bin", f"Restored {it.text()} to Desktop"])
        self.reload()

    def empty_bin(self):
        for fn in os.listdir(TRASH_DIR):
            p = os.path.join(TRASH_DIR, fn)
            if os.path.isdir(p): shutil.rmtree(p, ignore_errors=True)
            else: os.remove(p)
        self.reload()

def run_snip():
    fn = os.path.join(SHOT_DIR, f"ZocoSnip_{time.strftime('%Y%m%d_%H%M%S')}.png")
    if subprocess.call(["scrot", "-s", fn]) != 0:
        subprocess.call(["scrot", fn])
    if os.path.isfile(fn):
        subprocess.Popen(["notify-send", "ZocoOS Snipping Tool", f"Saved screenshot: {os.path.basename(fn)}"])

def watch_clipboard():
    app = QApplication(sys.argv)
    cb = app.clipboard()
    last = ""
    def on_change():
        nonlocal last
        t = cb.text().strip()
        if not t or t == last: return
        last = t
        hist = json.load(open(CLIP_DB)) if os.path.isfile(CLIP_DB) else list()
        if t in hist: hist.remove(t)
        hist.insert(0, t)
        json.dump(hist[:20], open(CLIP_DB, "w"))
    cb.dataChanged.connect(on_change)
    sys.exit(app.exec())

if __name__ == "__main__":
    mode = sys.argv.pop() if len(sys.argv) > 1 else "taskmgr"
    if mode == "snip":
        run_snip()
    elif mode == "daemon":
        watch_clipboard()
    elif mode == "cliphist":
        app = QApplication(sys.argv); w = ZocoClipboardPopup(); w.show(); sys.exit(app.exec())
    elif mode == "trash":
        app = QApplication(sys.argv); w = ZocoRecycleBin(); w.show(); sys.exit(app.exec())
    else:
        app = QApplication(sys.argv); w = ZocoTaskManager(); w.show(); sys.exit(app.exec())
