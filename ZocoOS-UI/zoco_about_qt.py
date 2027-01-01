import sys, os, platform, subprocess, psutil
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QPushButton
from PyQt6.QtCore import Qt
from zoco_win_kit import wrap_zoco_window

QSS = """
QWidget { background: #0d0f14; color: #f8fafc; font-family: Sans; }
QFrame#Card { background: #151923; border: 1px solid #262d3d; border-radius: 16px; padding: 14px; }
QPushButton { background: #2563eb; color: white; border-radius: 10px; padding: 8px 16px; font-weight: bold; }
"""

class AboutZocoOS(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowTitle("About ZocoOS"); self.setStyleSheet(QSS)
        lay = QVBoxLayout(self); lay.setAlignment(Qt.AlignmentFlag.AlignCenter); lay.setSpacing(14)
        hero = QLabel("⚡  ZocoOS GNU/Linux 1.0"); hero.setStyleSheet("font-size:28px;font-weight:bold;color:#38bdf8;"); hero.setAlignment(Qt.AlignmentFlag.AlignCenter); lay.addWidget(hero)
        sub = QLabel("Created & Engineered by Sarvesh Mahadevan"); sub.setStyleSheet("font-size:15px;font-weight:bold;color:#c084fc;"); sub.setAlignment(Qt.AlignmentFlag.AlignCenter); lay.addWidget(sub)
        card = QFrame(); card.setObjectName("Card"); card.setFixedWidth(540); cl = QVBoxLayout(card); cl.setSpacing(8)
        cpu = subprocess.getoutput("lscpu | grep 'Model name' | cut -d: -f2").strip() or platform.processor()
        ram = f"{psutil.virtual_memory().total // (1024**3)} GB DDR4/DDR5"
        dsk = f"{psutil.disk_usage('/').total // (1024**3)} GB NVMe SSD"
        for k, v in [("OS Edition", "ZocoOS 1.0 Flagship Desktop"), ("Architect", "Sarvesh Mahadevan"), ("Processor", cpu),
                     ("Memory", ram), ("Storage", dsk), ("Kernel", platform.release()), ("Built-In AI", "ZocoOS Neural Engine (Llama 3.2 Local)")]:
            r = QHBoxLayout(); kl = QLabel(k); kl.setStyleSheet("color:#94a3b8;font-weight:bold;"); vl = QLabel(v); vl.setStyleSheet("color:#f8fafc;font-weight:bold;")
            r.addWidget(kl); r.addStretch(); r.addWidget(vl); cl.addLayout(r)
        lay.addWidget(card)
        btn = QPushButton("✓ System Up to Date (ZocoOS 1.0)"); lay.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)

app = QApplication(sys.argv); w = AboutZocoOS(); shell = wrap_zoco_window(w, "About ZocoOS"); sys.exit(app.exec())
