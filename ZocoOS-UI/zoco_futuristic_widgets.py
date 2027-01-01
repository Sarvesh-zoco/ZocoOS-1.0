import os, time, subprocess
from PyQt6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QProgressBar
from PyQt6.QtCore import Qt, QTimer

class TelemetryHUD(QFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.setFixedSize(275, 138)
        self.setStyleSheet("QFrame{background:rgba(10,15,28,0.82);border:1px solid #38bdf8;border-radius:16px;}QLabel{color:#e2e8f0;font-size:11px;font-weight:bold;border:none;background:transparent;}QProgressBar{background:#1e293b;border:none;border-radius:5px;height:8px;text-align:center;}QProgressBar::chunk{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #38bdf8,stop:1 #c084fc);border-radius:5px;}")
        l = QVBoxLayout(self); l.setContentsMargins(12, 10, 12, 10); l.setSpacing(6)
        hdr = QLabel("⚡ NEURAL TELEMETRY CORE"); hdr.setStyleSheet("color:#38bdf8;font-size:12px;font-weight:bold;")
        l.addWidget(hdr)
        self.cpu_lbl = QLabel("CPU Load: 12%"); l.addWidget(self.cpu_lbl)
        self.cpu_bar = QProgressBar(); self.cpu_bar.setValue(12); self.cpu_bar.setTextVisible(False); l.addWidget(self.cpu_bar)
        self.ram_lbl = QLabel("Memory: 3.2 / 31.0 GB"); l.addWidget(self.ram_lbl)
        self.ram_bar = QProgressBar(); self.ram_bar.setValue(15); self.ram_bar.setTextVisible(False); l.addWidget(self.ram_bar)
        self.up_lbl = QLabel("Uptime: Active  •  Kernel ZocoOS 1.0"); self.up_lbl.setStyleSheet("color:#94a3b8;font-size:10px;"); l.addWidget(self.up_lbl)
        t = QTimer(self); t.timeout.connect(self.upd); t.start(2000); self.upd()

    def upd(self):
        try:
            load = float(open("/proc/loadavg").read().split()[0]) if os.path.exists("/proc/loadavg") else 0.4
            pct = min(100, max(4, int(load * 18)))
            self.cpu_lbl.setText(f"CPU Core Load: {pct}%  (Load {load:.2f})"); self.cpu_bar.setValue(pct)
            if os.path.exists("/proc/meminfo"):
                m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo") if ":" in l}
                used = (m["MemTotal"] - m["MemAvailable"]) // 1024
                tot = max(1, m["MemTotal"] // 1024)
                rp = min(100, int(used * 100 / tot))
                self.ram_lbl.setText(f"Neural RAM: {used} / {tot} MB ({rp}%)"); self.ram_bar.setValue(rp)
        except Exception: pass

class CyberClockWidget(QFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.setFixedSize(275, 92)
        self.setStyleSheet("QFrame{background:rgba(10,15,28,0.78);border:1px solid #c084fc;border-radius:16px;}QLabel{border:none;background:transparent;}")
        l = QVBoxLayout(self); l.setContentsMargins(14, 8, 14, 8); l.setSpacing(2)
        self.tm = QLabel(); self.tm.setStyleSheet("color:#f8fafc;font-size:28px;font-weight:bold;")
        self.dt = QLabel(); self.dt.setStyleSheet("color:#c084fc;font-size:11px;font-weight:bold;")
        l.addWidget(self.tm); l.addWidget(self.dt)
        t = QTimer(self); t.timeout.connect(self.upd); t.start(1000); self.upd()

    def upd(self):
        self.tm.setText(time.strftime("%I:%M:%S %p"))
        self.dt.setText(time.strftime("◈ %A, %d %b %Y  •  ZocoOS HUD"))

class QuickCommandBar(QFrame):
    def __init__(self, parent, run_fn):
        super().__init__(parent)
        self.setFixedSize(410, 44)
        self.setStyleSheet("QFrame{background:rgba(10,15,28,0.86);border:1px solid #38bdf8;border-radius:14px;}QPushButton{background:#1e293b;color:#38bdf8;border:1px solid #334155;border-radius:8px;padding:4px 10px;font-size:11px;font-weight:bold;}QPushButton:hover{background:#2563eb;color:white;border:1px solid #38bdf8;}")
        l = QHBoxLayout(self); l.setContentsMargins(8, 4, 8, 4); l.setSpacing(6)
        for lbl, cmd in [("✦ ZocoAI", "open_ai"), ("📄 Word", "open_word"), ("📊 Excel", "open_excel"), ("📽 Slides", "open_ppt"), ("⌘ Term", "open_terminal")]:
            b = QPushButton(lbl); b.clicked.connect(lambda _, c=cmd: run_fn(c)); l.addWidget(b)
