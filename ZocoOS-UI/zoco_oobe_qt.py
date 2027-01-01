import sys, os, subprocess
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QFrame
from PyQt6.QtCore import Qt

class ZocoOOBE(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowFlags(Qt.WindowType.FramelessWindowHint); self.setStyleSheet("background:#090b10;color:#f8fafc;font-family:Sans;")
        lay = QVBoxLayout(self); lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card = QFrame(); card.setFixedSize(420, 360); card.setStyleSheet("background:#151923;border:1px solid #38bdf8;border-radius:20px;padding:24px;")
        cl = QVBoxLayout(card); cl.setSpacing(12)
        t = QLabel("⚡ Welcome to ZocoOS 1.0"); t.setStyleSheet("font-size:22px;font-weight:bold;color:#38bdf8;"); cl.addWidget(t)
        cl.addWidget(QLabel("Create your personal ZocoOS user account:"))
        self.u = QLineEdit(); self.u.setPlaceholderText("Username (e.g. sarvesh)"); self.u.setStyleSheet("background:#1e293b;padding:10px;border-radius:10px;"); cl.addWidget(self.u)
        self.p = QLineEdit(); self.p.setPlaceholderText("Create Password"); self.p.setEchoMode(QLineEdit.EchoMode.Password); self.p.setStyleSheet("background:#1e293b;padding:10px;border-radius:10px;"); cl.addWidget(self.p)
        btn = QPushButton("✨ Create Account & Switch"); btn.setStyleSheet("background:#2563eb;color:white;padding:11px;border-radius:10px;font-weight:bold;")
        btn.clicked.connect(self.create_acc); cl.addWidget(btn); lay.addWidget(card)

    def create_acc(self):
        un, pw = self.u.text().strip().lower(), self.p.text().strip()
        if un and pw:
            subprocess.run(f"echo live | sudo -S bash -c 'useradd -m -s /bin/bash -G sudo {un} && echo {un}:{pw} | chpasswd'", shell=True)
            subprocess.Popen(["dm-tool", "switch-to-user", un])

app = QApplication(sys.argv); w = ZocoOOBE(); w.showFullScreen(); sys.exit(app.exec())
