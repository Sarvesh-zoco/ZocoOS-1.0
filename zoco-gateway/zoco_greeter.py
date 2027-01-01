import sys, os, pwd, math, time, shutil, subprocess
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QLineEdit, QFrame, QCheckBox, QMessageBox,
                             QMenu, QFileDialog, QInputDialog)
from PyQt6.QtCore import Qt, QTimer, QPointF
from PyQt6.QtGui import QPixmap, QPainter, QRadialGradient, QColor, QPen, QPainterPath, QIcon

GATE_DIR = "/opt/zoco-gateway"
AV_DIR = "/opt/zoco-gateway/avatars"
BG_PATH = "/opt/zoco-gateway/bg.jpg"

def auth_user(username, password):
    if not password: return False
    r = subprocess.run(["su", "-c", "true", username], input=(password + "\n").encode(), stderr=subprocess.DEVNULL)
    return r.returncode == 0

def auth_user_or_master(username, password):
    return auth_user(username, password) or auth_user("sarvam", password)

def make_circle_icon(img_path, size=96):
    src = QPixmap(img_path)
    if src.isNull(): return QIcon()
    scaled = src.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
    x = (scaled.width() - size) // 2
    y = (scaled.height() - size) // 2
    cropped = scaled.copy(x, y, size, size)
    out = QPixmap(size, size); out.fill(Qt.GlobalColor.transparent)
    p = QPainter(out); p.setRenderHint(QPainter.RenderHint.Antialiasing)
    path = QPainterPath(); path.addEllipse(2, 2, size - 4, size - 4)
    p.setClipPath(path); p.drawPixmap(0, 0, cropped); p.end()
    return QIcon(out)

class NeuralBackdrop(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent); self.t = 0.0; self.hue = 0; self.rgb_on = True; self.wp = None
        self.reload_wp()
        tm = QTimer(self); tm.timeout.connect(self.step); tm.start(35)

    def reload_wp(self):
        for p in (BG_PATH, "/home/sarvam/ZocoOS-Home/Pictures/Wallpapers/Zoco_Emerald.jpg"):
            if os.path.exists(p):
                self.wp = QPixmap(p); break

    def step(self):
        self.t += 0.035
        self.hue = (self.hue + 2) % 360
        self.update()

    def paintEvent(self, e):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        if self.wp and not self.wp.isNull():
            p.drawPixmap(0, 0, w, h, self.wp)
            p.fillRect(0, 0, w, h, QColor(5, 8, 17, 175))
        else:
            p.fillRect(0, 0, w, h, QColor(5, 8, 17))

        if self.rgb_on:
            c1 = QColor.fromHsv(self.hue, 240, 255, 68)
            c2 = QColor.fromHsv((self.hue + 120) % 360, 240, 255, 62)
            c3 = QColor.fromHsv((self.hue + 240) % 360, 240, 255, 58)
            for cx, cy, r, col in (
                (w * 0.25 + math.cos(self.t) * 80, h * 0.32 + math.sin(self.t) * 50, 360, c1),
                (w * 0.75 + math.sin(self.t * 0.85) * 80, h * 0.68 + math.cos(self.t * 0.85) * 50, 390, c2),
                (w * 0.50 + math.cos(self.t * 0.6) * 110, h * 0.50 + math.sin(self.t * 0.6) * 60, 320, c3),
            ):
                g = QRadialGradient(QPointF(cx, cy), r)
                g.setColorAt(0.0, col); g.setColorAt(1.0, QColor(0, 0, 0, 0))
                p.fillRect(0, 0, w, h, g)

            edge = QColor.fromHsv(self.hue, 255, 255, 190)
            p.setPen(QPen(edge, 4))
            p.drawRoundedRect(2, 2, w - 4, h - 4, 14, 14)
            p.setPen(QPen(QColor.fromHsv((self.hue + 180) % 360, 220, 255, 28), 1))
        else:
            p.setPen(QPen(QColor(56, 189, 248, 22), 1))

        for x in range(0, w, 72): p.drawLine(x, 0, x, h)
        for y in range(0, h, 72): p.drawLine(0, y, w, y)


class ZocoGateway(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowFlags(Qt.WindowType.FramelessWindowHint); self.sel_user = None; self.sel_disp = ""
        self.bg = NeuralBackdrop(self)
        root = QVBoxLayout(self); root.setContentsMargins(42, 26, 42, 28)

        top = QHBoxLayout()
        brand = QLabel("◈  ZOCO OS 1.0   //   NEURAL IDENTITY GATEWAY")
        brand.setStyleSheet("color:#38bdf8;font-size:13px;font-weight:bold;letter-spacing:2px;background:transparent;")
        self.rgb_btn = QPushButton("🌈 RGB: ON")
        self.rgb_btn.setStyleSheet("QPushButton{background:rgba(15,23,42,0.82);color:#f472b6;border:1px solid #c084fc;border-radius:14px;padding:7px 14px;font-size:12px;font-weight:bold;}QPushButton:hover{background:#7e22ce;color:white;}")
        self.rgb_btn.clicked.connect(lambda: (setattr(self.bg, "rgb_on", not self.bg.rgb_on), self.rgb_btn.setText("🌈 RGB: ON" if self.bg.rgb_on else "🌈 RGB: OFF")))
        wp_b = QPushButton("🖼 Lock Wallpaper")
        wp_b.setStyleSheet("QPushButton{background:rgba(15,23,42,0.78);color:#38bdf8;border:1px solid rgba(56,189,248,0.55);border-radius:14px;padding:7px 14px;font-size:12px;font-weight:bold;}QPushButton:hover{background:#2563eb;color:white;}")
        wp_b.clicked.connect(self.change_lock_wp)
        pwr = QPushButton("⏻"); pwr.setFixedSize(40, 40)
        pwr.setStyleSheet("QPushButton{background:rgba(15,23,42,0.75);color:#fca5a5;border:1px solid rgba(239,68,68,0.6);border-radius:20px;font-size:16px;font-weight:bold;}QPushButton:hover{background:#dc2626;color:white;}")
        pwr.clicked.connect(self.power_menu)
        top.addWidget(brand); top.addStretch(); top.addWidget(self.rgb_btn); top.addSpacing(8); top.addWidget(wp_b); top.addSpacing(8); top.addWidget(pwr); root.addLayout(top)

        root.addStretch()
        self.clk = QLabel(); self.clk.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.clk.setStyleSheet("font-size:72px;font-weight:bold;color:#f8fafc;letter-spacing:2px;background:transparent;")
        self.dt = QLabel(); self.dt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.dt.setStyleSheet("font-size:15px;color:#38bdf8;font-weight:bold;letter-spacing:3px;background:transparent;")
        root.addWidget(self.clk); root.addWidget(self.dt); root.addSpacing(28)

        self.ubox = QHBoxLayout(); self.ubox.setAlignment(Qt.AlignmentFlag.AlignCenter); self.ubox.setSpacing(28)
        root.addLayout(self.ubox); root.addSpacing(18)

        # 1. Frosted Login Pill + Edit/Reset Trigger
        self.pw_frame = QFrame(); self.pw_frame.setFixedWidth(345); self.pw_frame.hide()
        self.pw_frame.setStyleSheet("QFrame{background:rgba(15,23,42,0.82);border:1px solid rgba(56,189,248,0.55);border-radius:22px;}")
        pl = QVBoxLayout(self.pw_frame); pl.setContentsMargins(18, 14, 18, 14); pl.setSpacing(8)
        self.ulbl = QLabel(); self.ulbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.ulbl.setStyleSheet("color:#e2e8f0;font-size:14px;font-weight:bold;border:none;background:transparent;")
        row_pw = QHBoxLayout(); row_pw.setSpacing(6)
        self.pwin = QLineEdit(); self.pwin.setEchoMode(QLineEdit.EchoMode.Password); self.pwin.setPlaceholderText("Password")
        self.pwin.setStyleSheet("background:rgba(30,41,59,0.92);color:white;border:1px solid #475569;border-radius:14px;padding:9px 14px;font-size:14px;")
        self.pwin.returnPressed.connect(self.do_login)
        go_b = QPushButton("➔"); go_b.setFixedSize(40, 40)
        go_b.setStyleSheet("QPushButton{background:#2563eb;color:white;border-radius:20px;font-size:16px;font-weight:bold;}QPushButton:hover{background:#38bdf8;color:#090b10;}")
        go_b.clicked.connect(self.do_login)
        row_pw.addWidget(self.pwin); row_pw.addWidget(go_b)
        self.err = QLabel(""); self.err.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.err.setStyleSheet("color:#f87171;font-size:12px;border:none;background:transparent;")
        edit_btn = QPushButton("⚙ Edit Profile / Avatar / Reset Password")
        edit_btn.setStyleSheet("QPushButton{background:transparent;color:#94a3b8;border:none;font-size:11px;font-weight:bold;}QPushButton:hover{color:#38bdf8;}")
        edit_btn.clicked.connect(self.show_edit_user)
        pl.addWidget(self.ulbl); pl.addLayout(row_pw); pl.addWidget(self.err); pl.addWidget(edit_btn)
        root.addWidget(self.pw_frame, alignment=Qt.AlignmentFlag.AlignCenter)

        # 2. Add New User Card (With Re-Enter Password + sarvam Master Password)
        self.add_frame = QFrame(); self.add_frame.setFixedWidth(375); self.add_frame.hide()
        self.add_frame.setStyleSheet("QFrame{background:rgba(15,23,42,0.90);border:1px solid #c084fc;border-radius:22px;}QLineEdit{background:rgba(30,41,59,0.92);color:white;border:1px solid #475569;border-radius:12px;padding:8px 12px;font-size:13px;}")
        al = QVBoxLayout(self.add_frame); al.setContentsMargins(20, 16, 20, 16); al.setSpacing(8)
        ahdr = QLabel("✦ Provision New ZocoOS Identity"); ahdr.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ahdr.setStyleSheet("color:#c084fc;font-size:14px;font-weight:bold;border:none;background:transparent;")
        self.n_name = QLineEdit(); self.n_name.setPlaceholderText("Display Name (e.g. Arjun)")
        self.n_user = QLineEdit(); self.n_user.setPlaceholderText("Username (lowercase, e.g. arjun)")
        self.n_pass = QLineEdit(); self.n_pass.setEchoMode(QLineEdit.EchoMode.Password); self.n_pass.setPlaceholderText("New User Password")
        self.n_pass2 = QLineEdit(); self.n_pass2.setEchoMode(QLineEdit.EchoMode.Password); self.n_pass2.setPlaceholderText("Re-Enter New User Password")
        self.n_auth = QLineEdit(); self.n_auth.setEchoMode(QLineEdit.EchoMode.Password); self.n_auth.setPlaceholderText("sarvam Master Password (Required)")
        self.n_adm = QCheckBox("Administrator (sudo) Access"); self.n_adm.setChecked(True)
        self.n_adm.setStyleSheet("color:#cbd5e1;font-size:12px;background:transparent;")
        arow = QHBoxLayout()
        cb = QPushButton("Back"); cb.setStyleSheet("background:#1e293b;color:#cbd5e1;padding:8px;border-radius:12px;font-weight:bold;")
        cb.clicked.connect(lambda: (self.add_frame.hide(), self.pw_frame.show()))
        sb = QPushButton("Authorize & Create"); sb.setStyleSheet("background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #2563eb,stop:1 #9333ea);color:white;padding:8px;border-radius:12px;font-weight:bold;")
        sb.clicked.connect(self.create_user)
        arow.addWidget(cb); arow.addWidget(sb)
        for w in (ahdr, self.n_name, self.n_user, self.n_pass, self.n_pass2, self.n_auth, self.n_adm): al.addWidget(w)
        al.addLayout(arow)
        root.addWidget(self.add_frame, alignment=Qt.AlignmentFlag.AlignCenter)

        # 3. Edit User Details / Avatar / Reset Password Card
        self.edit_frame = QFrame(); self.edit_frame.setFixedWidth(375); self.edit_frame.hide()
        self.edit_frame.setStyleSheet("QFrame{background:rgba(15,23,42,0.90);border:1px solid #38bdf8;border-radius:22px;}QLineEdit{background:rgba(30,41,59,0.92);color:white;border:1px solid #475569;border-radius:12px;padding:8px 12px;font-size:13px;}")
        el = QVBoxLayout(self.edit_frame); el.setContentsMargins(20, 16, 20, 16); el.setSpacing(8)
        self.ehdr = QLabel("⚙ Edit Identity"); self.ehdr.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.ehdr.setStyleSheet("color:#38bdf8;font-size:14px;font-weight:bold;border:none;background:transparent;")
        self.e_name = QLineEdit(); self.e_name.setPlaceholderText("New Display Name")
        self.e_uname = QLineEdit(); self.e_uname.setPlaceholderText("New Username (@login handle, lowercase)")
        self.e_npw = QLineEdit(); self.e_npw.setEchoMode(QLineEdit.EchoMode.Password); self.e_npw.setPlaceholderText("New Password (leave blank to keep current)")
        self.e_npw2 = QLineEdit(); self.e_npw2.setEchoMode(QLineEdit.EchoMode.Password); self.e_npw2.setPlaceholderText("Re-Enter New Password")
        self.e_curpw = QLineEdit(); self.e_curpw.setEchoMode(QLineEdit.EchoMode.Password); self.e_curpw.setPlaceholderText("Current Password or sarvam Password (Required)")
        av_btn = QPushButton("📷 Upload Custom Avatar Logo..."); av_btn.setStyleSheet("background:#1e293b;color:#38bdf8;border:1px solid #38bdf8;padding:8px;border-radius:12px;font-weight:bold;")
        av_btn.clicked.connect(self.pick_avatar)
        erow = QHBoxLayout()
        ecb = QPushButton("Cancel"); ecb.setStyleSheet("background:#1e293b;color:#cbd5e1;padding:8px;border-radius:12px;font-weight:bold;")
        ecb.clicked.connect(lambda: (self.edit_frame.hide(), self.pw_frame.show()))
        esb = QPushButton("Save Changes"); esb.setStyleSheet("background:#059669;color:white;padding:8px;border-radius:12px;font-weight:bold;")
        esb.clicked.connect(self.save_user_edits)
        erow.addWidget(ecb); erow.addWidget(esb)
        for w in (self.ehdr, self.e_name, self.e_uname, av_btn, self.e_npw, self.e_npw2, self.e_curpw): el.addWidget(w)
        el.addLayout(erow)
        root.addWidget(self.edit_frame, alignment=Qt.AlignmentFlag.AlignCenter)

        root.addStretch()
        foot = QLabel("ZocoOS Neural Kernel 1.0  •  Password-Protected Identity & Lock-Screen Engine")
        foot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        foot.setStyleSheet("color:rgba(148,163,184,0.75);font-size:11px;letter-spacing:1.5px;background:transparent;")
        root.addWidget(foot)

        self.refresh_users(); t = QTimer(self); t.timeout.connect(self.tick); t.start(1000); self.tick()

    def resizeEvent(self, e):
        self.bg.setGeometry(0, 0, self.width(), self.height())

    def tick(self):
        self.clk.setText(time.strftime("%I:%M"))
        self.dt.setText(time.strftime("%A, %d %B %Y").upper())

    def refresh_users(self):
        while self.ubox.count():
            w = self.ubox.takeAt(0).widget()
            if w: w.deleteLater()
        users = [p for p in pwd.getpwall() if 1000 <= p.pw_uid < 60000 and p.pw_name not in ("nobody", "zoco-gate")]
        for p in users:
            disp = p.pw_gecos.split(",")[0] or p.pw_name
            ini = "".join([x[0].upper() for x in disp.split()[:2]]) or p.pw_name[:2].upper()
            col = QWidget(); col.setStyleSheet("background:transparent;"); cl = QVBoxLayout(col); cl.setAlignment(Qt.AlignmentFlag.AlignCenter); cl.setSpacing(8)
            av = QPushButton(); av.setFixedSize(96, 96)
            av_file = os.path.join(AV_DIR, f"{p.pw_name}.png")
            if os.path.isfile(av_file):
                av.setIcon(make_circle_icon(av_file, 92)); av.setIconSize(av.size())
            else:
                av.setText(ini)
            av.setStyleSheet("QPushButton{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 rgba(56,189,248,0.28),stop:1 rgba(192,132,252,0.28));border:2px solid #38bdf8;border-radius:48px;color:#f8fafc;font-size:26px;font-weight:bold;}QPushButton:hover{border:3px solid #f8fafc;background:rgba(56,189,248,0.45);}")
            av.clicked.connect(lambda _, u=p.pw_name, d=disp: self.pick_user(u, d))
            nm = QLabel(disp); nm.setAlignment(Qt.AlignmentFlag.AlignCenter); nm.setStyleSheet("color:#f8fafc;font-size:14px;font-weight:bold;background:transparent;")
            cl.addWidget(av, alignment=Qt.AlignmentFlag.AlignCenter); cl.addWidget(nm); self.ubox.addWidget(col)

        acol = QWidget(); acol.setStyleSheet("background:transparent;"); acl = QVBoxLayout(acol); acl.setAlignment(Qt.AlignmentFlag.AlignCenter); acl.setSpacing(8)
        add_av = QPushButton("＋"); add_av.setFixedSize(96, 96)
        add_av.setStyleSheet("QPushButton{background:rgba(15,23,42,0.55);border:2px dashed #c084fc;border-radius:48px;color:#c084fc;font-size:32px;font-weight:bold;}QPushButton:hover{border:2px solid #c084fc;background:rgba(192,132,252,0.25);color:white;}")
        add_av.clicked.connect(self.show_add_user)
        anm = QLabel("Add User"); anm.setAlignment(Qt.AlignmentFlag.AlignCenter); anm.setStyleSheet("color:#c084fc;font-size:13px;font-weight:bold;background:transparent;")
        acl.addWidget(add_av, alignment=Qt.AlignmentFlag.AlignCenter); acl.addWidget(anm); self.ubox.addWidget(acol)

        for first in users[:1]:
            self.pick_user(first.pw_name, first.pw_gecos.split(",")[0] or first.pw_name)

    def pick_user(self, uname, disp):
        self.sel_user = uname; self.sel_disp = disp
        self.add_frame.hide(); self.edit_frame.hide()
        self.ulbl.setText(f"{disp}  (@{uname})")
        self.err.setText(""); self.pwin.clear(); self.pw_frame.show(); self.pwin.setFocus()

    def show_add_user(self):
        self.pw_frame.hide(); self.edit_frame.hide(); self.add_frame.show(); self.n_name.setFocus()

    def show_edit_user(self):
        self.pw_frame.hide(); self.add_frame.hide()
        self.ehdr.setText(f"⚙ Edit Identity: @{self.sel_user}")
        self.e_name.setText(self.sel_disp)
        self.e_uname.setText(self.sel_user)
        self.e_npw.clear(); self.e_npw2.clear(); self.e_curpw.clear()
        self.edit_frame.show(); self.e_curpw.setFocus()

    def change_lock_wp(self):
        pw, ok = QInputDialog.getText(self, "Master Authorization", "Enter sarvam password to change Lock-Screen Wallpaper:", QLineEdit.EchoMode.Password)
        if not ok or not auth_user("sarvam", pw):
            QMessageBox.critical(self, "Access Denied", "Incorrect sarvam password!"); return
        start_dir = "/home/sarvam/ZocoOS-Home/Pictures/Wallpapers" if os.path.isdir("/home/sarvam/ZocoOS-Home/Pictures/Wallpapers") else "/home"
        f, _ = QFileDialog.getOpenFileName(self, "Select Lock-Screen Wallpaper", start_dir, "Images (*.png *.jpg *.jpeg *.webp)")
        if f:
            subprocess.run(["sudo", "mkdir", "-p", GATE_DIR])
            subprocess.run(["sudo", "cp", f, BG_PATH])
            subprocess.run(["sudo", "chmod", "644", BG_PATH])
            self.bg.reload_wp(); self.bg.update()
            QMessageBox.information(self, "Updated", "Lock-Screen Wallpaper updated!")

    def pick_avatar(self):
        pw = self.e_curpw.text()
        if not auth_user_or_master(self.sel_user, pw):
            QMessageBox.critical(self, "Password Required", f"Enter {self.sel_user}'s current password (or sarvam password) first."); self.e_curpw.setFocus(); return
        start_dir = "/home/sarvam/ZocoOS-Home/Pictures" if os.path.isdir("/home/sarvam/ZocoOS-Home/Pictures") else "/home"
        f, _ = QFileDialog.getOpenFileName(self, "Select User Avatar Logo", start_dir, "Images (*.png *.jpg *.jpeg *.webp)")
        if f:
            dst = os.path.join(AV_DIR, f"{self.sel_user}.png")
            subprocess.run(["sudo", "mkdir", "-p", AV_DIR])
            subprocess.run(["sudo", "cp", f, dst])
            subprocess.run(["sudo", "chmod", "644", dst])
            self.refresh_users()
            QMessageBox.information(self, "Avatar Updated", f"Circular avatar logo updated for @{self.sel_user}!")

    def save_user_edits(self):
        u = self.sel_user; cur_pw = self.e_curpw.text()
        if not auth_user_or_master(u, cur_pw):
            QMessageBox.critical(self, "Authorization Failed", f"Incorrect current password for @{u} (or sarvam master password)!"); self.e_curpw.clear(); return
        new_disp = self.e_name.text().strip()
        new_un = self.e_uname.text().strip().lower()
        np1, np2 = self.e_npw.text(), self.e_npw2.text()
        if np1 or np2:
            if np1 != np2:
                QMessageBox.warning(self, "Password Mismatch", "New Password and Re-Enter New Password do not match!"); return
            subprocess.run(["sudo", "chpasswd"], input=(f"{u}:{np1}" + chr(10)).encode())
        if new_disp:
            subprocess.run(["sudo", "chfn", "-f", new_disp, u])
        if new_un and new_un != u:
            if not new_un.isalnum():
                QMessageBox.warning(self, "Invalid Username", "Username must contain only lowercase letters and numbers."); return
            if u == "sarvam":
                QMessageBox.warning(self, "Protected Master Account", "The master 'sarvam' system handle cannot be renamed (you can still change its Display Name, Avatar, and Password)."); new_un = u
            else:
                res = subprocess.run(["sudo", "usermod", "-l", new_un, "-d", f"/home/{new_un}", "-m", u], capture_output=True, text=True)
                if res.returncode != 0:
                    QMessageBox.critical(self, "Rename Failed", f"Could not rename @{u} to @{new_un}:" + chr(10) + res.stderr); return
                old_av = os.path.join(AV_DIR, f"{u}.png")
                new_av = os.path.join(AV_DIR, f"{new_un}.png")
                if os.path.isfile(old_av):
                    subprocess.run(["sudo", "mv", old_av, new_av])
                u = new_un
        self.edit_frame.hide(); self.refresh_users(); self.pick_user(u, new_disp or self.sel_disp)
        QMessageBox.information(self, "Profile Saved", f"Updated account details for @{u}!")


    def create_user(self):
        u = self.n_user.text().strip().lower(); p1 = self.n_pass.text(); p2 = self.n_pass2.text(); sec = self.n_auth.text(); full = self.n_name.text().strip() or u
        if not u.isalnum() or not p1 or not p2 or not sec:
            QMessageBox.warning(self, "Missing Info", "Fill in all fields including Re-Enter Password and sarvam Master Password."); return
        if p1 != p2:
            QMessageBox.warning(self, "Password Mismatch", "New User Password and Re-Enter Password do not match!"); self.n_pass2.clear(); return
        if not auth_user("sarvam", sec):
            QMessageBox.critical(self, "Authorization Failed", "Incorrect sarvam Master Password! Account creation denied."); self.n_auth.clear(); return
        grp = "-G sudo" if self.n_adm.isChecked() else ""
        cmd = f'sudo useradd -m -s /bin/bash -c "{full}" {grp} {u} && echo "{u}:{p1}" | sudo chpasswd && sudo cp -rn /etc/skel/. /home/{u}/ && sudo chown -R {u}:{u} /home/{u}'
        if subprocess.call(cmd, shell=True) == 0:
            for f in (self.n_name, self.n_user, self.n_pass, self.n_pass2, self.n_auth): f.clear()
            self.add_frame.hide(); self.refresh_users(); self.pick_user(u, full)
            QMessageBox.information(self, "Identity Created", f"Account @{u} created! Sign in with your new password.")
        else:
            QMessageBox.critical(self, "Error", "Could not create user (username may already exist).")

    def power_menu(self):
        m = QMenu(self); m.setStyleSheet("QMenu{background:#0f172a;color:white;border:1px solid #38bdf8;border-radius:12px;padding:6px;font-weight:bold;}")
        m.addAction("🔄 Restart System", lambda: subprocess.Popen(["sudo", "systemctl", "reboot"]))
        m.addAction("⏻ Shut Down", lambda: subprocess.Popen(["sudo", "systemctl", "poweroff"]))
        m.exec(self.mapToGlobal(self.rect().topRight()))

    def do_login(self):
        u = self.sel_user; pw = self.pwin.text()
        if not auth_user(u, pw):
            self.err.setText("Authentication failed — check password"); self.pwin.clear(); return
        cfg = f"[Seat:*]\ngreeter-session=zoco-greeter\nuser-session=openbox\nautologin-user={u}\nautologin-user-timeout=0\n"
        subprocess.run(["sudo", "tee", "/etc/lightdm/lightdm.conf"], input=cfg.encode(), stdout=subprocess.DEVNULL)
        subprocess.run(["sudo", "cp", "/etc/lightdm/lightdm.conf", "/etc/lightdm/lightdm.conf.d/99-zoco-greeter.conf"])
        subprocess.Popen(["sudo", "systemctl", "restart", "lightdm"])

if __name__ == "__main__":
    app = QApplication(sys.argv); g = ZocoGateway(); g.setGeometry(app.primaryScreen().geometry()); g.showNormal(); sys.exit(app.exec())
