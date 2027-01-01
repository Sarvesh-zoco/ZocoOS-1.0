from zoco_win_kit import wrap_zoco_window
import sys, os, json, subprocess, psutil
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
                             QFrame, QProgressBar, QTableWidget, QTableWidgetItem, QLineEdit, QHeaderView)
from PyQt6.QtCore import Qt, QTimer

BASE, APPS_DB = os.path.expanduser("~/ZocoOS-UI"), os.path.expanduser("~/ZocoOS-UI/apps.json")
QSS = """
QWidget { background: #0d0f14; color: #f8fafc; font-family: Sans; }
QFrame#Card { background: #161a24; border: 1px solid #232938; border-radius: 16px; padding: 10px; }
QProgressBar { background: #1e2330; border-radius: 7px; height: 14px; text-align: center; font-weight: bold; }
QProgressBar::chunk { background: #38bdf8; border-radius: 7px; }
QPushButton { background: #2563eb; color: white; border-radius: 10px; padding: 6px 14px; font-weight: bold; }
QTableWidget { background: #12151e; border: 1px solid #232938; border-radius: 12px; gridline-color: #1e2330; }
"""
class ZocoTaskMgr(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowTitle("ZocoOS Task Manager"); self.resize(840, 540); self.setStyleSheet(QSS)
        lay = QVBoxLayout(self); bars = QHBoxLayout()
        self.cpu_b, self.ram_b, self.dsk_b = QProgressBar(), QProgressBar(), QProgressBar()
        for lbl, bar in [("CPU", self.cpu_b), ("RAM", self.ram_b), ("NVMe Disk", self.dsk_b)]:
            c = QFrame(); c.setObjectName("Card"); cl = QVBoxLayout(c); cl.addWidget(QLabel(lbl)); cl.addWidget(bar); bars.addWidget(c)
        lay.addLayout(bars); self.tbl = QTableWidget(0, 4); self.tbl.setHorizontalHeaderLabels(["PID", "Process", "CPU %", "RAM MB"])
        self.tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); lay.addWidget(self.tbl)
        kill_b = QPushButton("End Selected Process"); kill_b.setStyleSheet("background: #dc2626;"); kill_b.clicked.connect(self.kill_sel); lay.addWidget(kill_b)
        t = QTimer(self); t.timeout.connect(self.refresh); t.start(2000); self.refresh()

    def refresh(self):
        self.cpu_b.setValue(int(psutil.cpu_percent())); self.ram_b.setValue(int(psutil.virtual_memory().percent)); self.dsk_b.setValue(int(psutil.disk_usage("/").percent))
        procs = sorted(psutil.process_iter(["pid", "name", "cpu_percent", "memory_info"]), key=lambda p: p.info["memory_info"].rss if p.info["memory_info"] else 0, reverse=True)[:18]
        self.tbl.setRowCount(len(procs))
        for r, p in enumerate(procs):
            self.tbl.setItem(r, 0, QTableWidgetItem(str(p.info["pid"]))); self.tbl.setItem(r, 1, QTableWidgetItem(str(p.info["name"])))
            self.tbl.setItem(r, 2, QTableWidgetItem(f"{p.info['cpu_percent']:.1f}")); self.tbl.setItem(r, 3, QTableWidgetItem(f"{(p.info['memory_info'].rss if p.info['memory_info'] else 0)//1048576}"))

    def kill_sel(self):
        r = self.tbl.currentRow()
        if r >= 0: subprocess.run(["kill", "-9", self.tbl.item(r, 0).text()]); self.refresh()

class ZocoAppMgr(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowTitle("ZocoOS App Manager"); self.resize(620, 460); self.setStyleSheet(QSS)
        lay = QVBoxLayout(self); row = QHBoxLayout(); self.nm = QLineEdit(); self.nm.setPlaceholderText("App Name (e.g. VLC)"); self.cm = QLineEdit(); self.cm.setPlaceholderText("Command (e.g. vlc)")
        add_b = QPushButton("+ Add App"); add_b.clicked.connect(self.add_app); row.addWidget(self.nm); row.addWidget(self.cm); row.addWidget(add_b); lay.addLayout(row)
        self.lst = QTableWidget(0, 3); self.lst.setHorizontalHeaderLabels(["App Name", "Command", "Grid"]); self.lst.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); lay.addWidget(self.lst)
        del_b = QPushButton("Remove Selected App"); del_b.setStyleSheet("background: #dc2626;"); del_b.clicked.connect(self.del_app); lay.addWidget(del_b); self.reload()

    def reload(self):
        self.apps = json.load(open(APPS_DB)); self.lst.setRowCount(len(self.apps))
        for i, a in enumerate(self.apps):
            self.lst.setItem(i, 0, QTableWidgetItem(a["name"])); self.lst.setItem(i, 1, QTableWidgetItem(a["cmd"])); self.lst.setItem(i, 2, QTableWidgetItem(f"{a['gx']},{a['gy']}"))

    def add_app(self):
        if self.nm.text().strip() and self.cm.text().strip():
            self.apps.append({"name": self.nm.text().strip(), "icon": self.nm.text().strip(), "color": "#38bdf8", "cmd": self.cm.text().strip(), "gx": len(self.apps)//5, "gy": len(self.apps)%5})
            json.dump(self.apps, open(APPS_DB, "w"), indent=2); self.nm.clear(); self.cm.clear(); self.reload()

    def del_app(self):
        r = self.lst.currentRow()
        if r >= 0: self.apps.pop(r); json.dump(self.apps, open(APPS_DB, "w"), indent=2); self.reload()

app = QApplication(sys.argv); w = ZocoAppMgr() if len(sys.argv)>1 and sys.argv[1]=="apps" else ZocoTaskMgr(); shell = wrap_zoco_window(w, w.windowTitle()); sys.exit(app.exec())
