import sys, os, pwd, json, subprocess
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QLineEdit, QFrame, QCheckBox, QStackedWidget, QWidget, QMessageBox)
from PyQt6.QtCore import Qt

REG_FILE = "/var/lib/zoco-mail/registry.json"

def get_primary_email(uname):
    if os.path.isfile(REG_FILE):
        try:
            reg = json.load(open(REG_FILE))
            mine = [a for a, o in reg.items() if o == uname]
            if mine: return sorted(mine).pop(0)
        except Exception: pass
    return f"{uname}@zoco.com"

class ZocoServiceGateway(QDialog):
    def __init__(self, app_title="Zoco Mail", accent="#38bdf8", subtitle="Sign in to continue to your @zoco.com workspace", parent=None):
        super().__init__(parent)
        self.app_title = app_title
        self.accent = accent
        self.authed_user = None
        self.sel_user = None
        self.sel_disp = ""

        self.setWindowTitle(f"Sign in — {app_title}")
        self.setFixedSize(460, 540)
        self.setStyleSheet(f"""
            QDialog {{ background: #090d16; color: #f8fafc; font-family: Sans; }}
            QFrame#Card {{ background: #111827; border: 1px solid #1e293b; border-radius: 22px; }}
            QPushButton#AccRow {{ background: #161f33; border: 1px solid #26334d; border-radius: 14px; padding: 10px 14px; text-align: left; color: #f8fafc; font-size: 13px; }}
            QPushButton#AccRow:hover {{ border: 1px solid {accent}; background: #1e293b; }}
            QLineEdit {{ background: #0f172a; color: white; border: 1px solid #334155; border-radius: 12px; padding: 11px 14px; font-size: 14px; }}
            QLineEdit:focus {{ border: 1px solid {accent}; }}
        """)

        outer = QVBoxLayout(self); outer.setContentsMargins(24, 24, 24, 24)
        card = QFrame(); card.setObjectName("Card")
        cl = QVBoxLayout(card); cl.setContentsMargins(28, 26, 28, 26); cl.setSpacing(12)

        logo = QLabel(f"◈  ZOCO  •  {app_title.upper()}")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setStyleSheet(f"color:{accent};font-size:13px;font-weight:bold;letter-spacing:2px;")
        cl.addWidget(logo)

        self.stack = QStackedWidget()

        # Step 1: Google-style Account Chooser
        p1 = QWidget(); l1 = QVBoxLayout(p1); l1.setContentsMargins(0, 6, 0, 0); l1.setSpacing(10)
        h1 = QLabel("Choose an account"); h1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        h1.setStyleSheet("font-size:22px;font-weight:bold;color:#f8fafc;")
        s1 = QLabel(subtitle); s1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s1.setStyleSheet("font-size:12px;color:#94a3b8;padding-bottom:6px;")
        l1.addWidget(h1); l1.addWidget(s1)

        users = [p for p in pwd.getpwall() if 1000 <= p.pw_uid < 60000 and p.pw_name not in ("nobody", "zoco-gate")]
        for u in users:
            disp = u.pw_gecos.split(",").pop(0) or u.pw_name
            mail = get_primary_email(u.pw_name)
            btn = QPushButton(f"●  {disp}\n     {mail}")
            btn.setObjectName("AccRow")
            btn.clicked.connect(lambda _, un=u.pw_name, dn=disp, em=mail: self.choose_account(un, dn, em))
            l1.addWidget(btn)

        other_b = QPushButton("＋  Use another ZocoOS account")
        other_b.setObjectName("AccRow")
        other_b.setStyleSheet(f"QPushButton#AccRow{{color:{accent};font-weight:bold;border:1px dashed #334155;}}QPushButton#AccRow:hover{{border:1px solid {accent};}}")
        other_b.clicked.connect(self.manual_account)
        l1.addWidget(other_b)
        l1.addStretch()
        self.stack.addWidget(p1)

        # Step 2: Gmail-style Password Verification Card
        p2 = QWidget(); l2 = QVBoxLayout(p2); l2.setContentsMargins(0, 6, 0, 0); l2.setSpacing(12)
        self.w_title = QLabel("Welcome"); self.w_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.w_title.setStyleSheet("font-size:22px;font-weight:bold;color:#f8fafc;")
        self.pill = QPushButton("▾  sarvam@zoco.com")
        self.pill.setStyleSheet("background:#1e293b;color:#e2e8f0;border:1px solid #334155;border-radius:16px;padding:6px 14px;font-size:12px;font-weight:bold;")
        self.pill.clicked.connect(lambda: self.stack.setCurrentIndex(0))

        self.pw_in = QLineEdit(); self.pw_in.setEchoMode(QLineEdit.EchoMode.Password)
        self.pw_in.setPlaceholderText("Enter your ZocoOS password")
        self.pw_in.returnPressed.connect(self.verify_login)

        show_cb = QCheckBox("Show password")
        show_cb.setStyleSheet("color:#94a3b8;font-size:12px;")
        show_cb.toggled.connect(lambda v: self.pw_in.setEchoMode(QLineEdit.EchoMode.Normal if v else QLineEdit.EchoMode.Password))

        self.err_lbl = QLabel("")
        self.err_lbl.setStyleSheet("color:#f87171;font-size:12px;font-weight:bold;")

        brow = QHBoxLayout()
        back_b = QPushButton("← Back")
        back_b.setStyleSheet("background:transparent;color:#94a3b8;border:none;font-weight:bold;padding:8px;")
        back_b.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        next_b = QPushButton("Next  ➔")
        next_b.setStyleSheet(f"background:{accent};color:#090d16;border:none;border-radius:12px;padding:10px 22px;font-weight:bold;font-size:13px;")
        next_b.clicked.connect(self.verify_login)
        brow.addWidget(back_b); brow.addStretch(); brow.addWidget(next_b)

        l2.addWidget(self.w_title)
        l2.addWidget(self.pill, alignment=Qt.AlignmentFlag.AlignCenter)
        l2.addSpacing(8)
        l2.addWidget(self.pw_in)
        l2.addWidget(show_cb)
        l2.addWidget(self.err_lbl)
        l2.addStretch()
        l2.addLayout(brow)
        self.stack.addWidget(p2)

        cl.addWidget(self.stack, 1)
        outer.addWidget(card)

    def choose_account(self, uname, disp, mail):
        self.sel_user = uname; self.sel_disp = disp
        self.w_title.setText(f"Welcome, {disp}")
        self.pill.setText(f"▾  {mail}  (@{uname})")
        self.err_lbl.setText(""); self.pw_in.clear()
        self.stack.setCurrentIndex(1)
        self.pw_in.setFocus()

    def manual_account(self):
        from PyQt6.QtWidgets import QInputDialog
        un, ok = QInputDialog.getText(self, "ZocoOS Account", "Enter ZocoOS username:")
        if ok and un.strip():
            u = un.strip().lower()
            self.choose_account(u, u, get_primary_email(u))

    def verify_login(self):
        pw = self.pw_in.text()
        if not pw:
            self.err_lbl.setText("Enter your password to continue."); return
        chk = subprocess.run(["su", "-c", "true", self.sel_user], input=(pw + "\n").encode(), stderr=subprocess.DEVNULL)
        if chk.returncode != 0:
            self.err_lbl.setText("Wrong password. Try again."); self.pw_in.clear(); return
        self.authed_user = self.sel_user
        self.accept()
