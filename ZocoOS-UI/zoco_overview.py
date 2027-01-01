import sys, os, time, signal, subprocess
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QLineEdit, QFrame, QToolButton)
from PyQt6.QtCore import Qt, QSize, QRect, QTimer, QPropertyAnimation, QEasingCurve, QParallelAnimationGroup
from PyQt6.QtGui import QIcon, QPixmap

BASE = os.path.expanduser("~/ZocoOS-UI")
LOCK_FILE = "/tmp/zoco_overview_daemon.pid"

def get_app_icon(name):
    for ext in ("png", "svg"):
        p = os.path.join(BASE, "icons", f"{name}.{ext}")
        if os.path.isfile(p): return QIcon(p)
    return QIcon.fromTheme("application-x-executable")

class ZocoOverviewDaemon(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ZocoOverview")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setStyleSheet("""
            QWidget#Root { background: rgba(14, 17, 23, 0.94); color: #f8fafc; font-family: Sans; }
            QLineEdit#OvSearch { background: #232731; color: #f8fafc; border: 1px solid #3b4150; border-radius: 20px; padding: 10px 20px; font-size: 14px; }
            QLineEdit#OvSearch:focus { border: 2px solid #38bdf8; }
            QFrame#WinCard { background: #1c2028; border: 2px solid #334155; border-radius: 18px; }
            QFrame#WinCard:hover { border: 2px solid #38bdf8; background: #242934; }
            QPushButton#CloseTabBtn { background: rgba(30, 41, 59, 0.92); color: #cbd5e1; border: 1px solid #475569; border-radius: 14px; font-weight: bold; font-size: 13px; }
            QPushButton#CloseTabBtn:hover { background: #ef4444; color: #ffffff; border: 1px solid #f87171; }
            QFrame#NextWsPeek { background: rgba(28, 32, 40, 0.72); border: 1px solid #333947; border-top-left-radius: 18px; border-bottom-left-radius: 18px; }
            QFrame#BottomDock { background: rgba(30, 34, 42, 0.95); border: 1px solid rgba(255,255,255,0.12); border-radius: 24px; }
            QToolButton#DockApp { background: transparent; border: none; border-radius: 14px; padding: 6px; }
            QToolButton#DockApp:hover { background: rgba(255,255,255,0.16); }
        """)
        self.setObjectName("Root")
        self.prev_wid = ""

        self.anim_op = QPropertyAnimation(self, b"windowOpacity")
        self.anim_op.setDuration(220)
        self.anim_op.setEasingCurve(QEasingCurve.Type.OutExpo)

        self.anim_geo = QPropertyAnimation(self, b"geometry")
        self.anim_geo.setDuration(220)
        self.anim_geo.setEasingCurve(QEasingCurve.Type.OutExpo)

        self.anim_grp = QParallelAnimationGroup(self)
        self.anim_grp.addAnimation(self.anim_op)
        self.anim_grp.addAnimation(self.anim_geo)

        root = QVBoxLayout(self); root.setContentsMargins(0, 18, 0, 22); root.setSpacing(14)

        self.search = QLineEdit(); self.search.setObjectName("OvSearch")
        self.search.setFixedWidth(380); self.search.setPlaceholderText("🔍  Type to search...")
        self.search.returnPressed.connect(self.launch_first_match)
        self.search.textChanged.connect(self.filter_apps)
        root.addWidget(self.search, alignment=Qt.AlignmentFlag.AlignCenter)

        self.ws_bar = QHBoxLayout(); self.ws_bar.setAlignment(Qt.AlignmentFlag.AlignCenter); self.ws_bar.setSpacing(10)
        root.addLayout(self.ws_bar)

        self.mid = QHBoxLayout(); self.mid.setContentsMargins(60, 8, 0, 8); self.mid.setSpacing(24)
        root.addLayout(self.mid, 1)

        dock = QFrame(); dock.setObjectName("BottomDock")
        dl = QHBoxLayout(dock); dl.setContentsMargins(16, 8, 16, 8); dl.setSpacing(12)
        self.dock_btns = list()
        dock_items = (
            ("Terminal", "/usr/local/bin/zoco-terminal"),
            ("Files", f"python3 {BASE}/zoco_apps_qt.py files"),
            ("Zoco Photos", f"python3 {BASE}/zoco_photos.py"),
            ("Chrome", "/usr/local/bin/google-chrome"),
            ("Zoco Teams", f"python3 {BASE}/zoco_teams_pro.py"),
            ("Zoco Word", f"python3 {BASE}/zoco_word_pro.py"),
            ("Zoco Settings", f"python3 {BASE}/zoco_settings_qt.py Wi-Fi"),
            ("ZocoOS AI", f"python3 {BASE}/zoco_ai_panel.py"),
        )
        for nm, cmd in dock_items:
            b = QToolButton(); b.setObjectName("DockApp")
            b.setIcon(get_app_icon(nm)); b.setIconSize(QSize(40, 40))
            b.setToolTip(nm); b.setFixedSize(56, 56)
            b.clicked.connect(lambda _, c=cmd: (subprocess.Popen(c, shell=True), self.hide_smooth(restore=False)))
            dl.addWidget(b); self.dock_btns.append((nm, cmd, b))
        root.addWidget(dock, alignment=Qt.AlignmentFlag.AlignCenter)

    def clear_layout(self, lay):
        while lay.count():
            it = lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()
            elif it.layout(): self.clear_layout(it.layout())

    def rebuild_cards(self):
        self.clear_layout(self.ws_bar)
        self.clear_layout(self.mid)

        cur_ws = subprocess.getoutput("wmctrl -d 2>/dev/null | grep '*' | awk '{print $1}'").strip()
        cur_idx = int(cur_ws) if cur_ws.isdigit() else 0
        ws_cnt = max(2, min(6, int(subprocess.getoutput("wmctrl -d 2>/dev/null | wc -l").strip() or 2)))
        for i in range(ws_cnt):
            wb = QPushButton(f"WS {i+1}")
            wb.setStyleSheet("background:#2563eb;color:white;border:none;border-radius:10px;padding:4px 12px;font-weight:bold;font-size:11px;" if i == cur_idx else "background:#282c34;color:#94a3b8;border:none;border-radius:10px;padding:4px 12px;font-weight:bold;font-size:11px;")
            wb.clicked.connect(lambda _, idx=i: (subprocess.run(["wmctrl", "-s", str(idx)]), self.hide_smooth(restore=False)))
            self.ws_bar.addWidget(wb)

        self.mid.addStretch()
        wins = list()
        raw = subprocess.getoutput("wmctrl -lx 2>/dev/null")
        for line in raw.splitlines():
            parts = line.split(None, 4)
            if len(parts) < 5: continue
            wid, ws, wcls, host, title = parts
            if any(k in wcls.lower() or k in title.lower() for k in ("zoco_qt_desktop", "zocodesktop", "zocotopbar", "zocooverview", "zoco_overview")) or ws == "-1":
                continue
            wins.append((wid, int(ws) + 1 if ws.isdigit() else 1, wcls.split(".").pop(), title))

        scr = QApplication.primaryScreen()
        if not wins:
            card = QFrame(); card.setObjectName("WinCard"); card.setFixedSize(680, 400)
            cl = QVBoxLayout(card); cl.setContentsMargins(10, 10, 10, 10)
            prev = QLabel(); prev.setAlignment(Qt.AlignmentFlag.AlignCenter)
            wp_file = os.path.join(BASE, "wallpaper.txt")
            wp_path = open(wp_file).read().strip() if os.path.isfile(wp_file) else os.path.expanduser("~/ZocoOS-Home/Pictures/Wallpapers/Zoco_Emerald.jpg")
            if os.path.isfile(wp_path):
                prev.setPixmap(QPixmap(wp_path).scaled(656, 376, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation))
            cl.addWidget(prev)
            card.mousePressEvent = lambda _: self.hide_smooth(restore=False)
            self.mid.addWidget(card)
        else:
            cw = min(640, max(290, 960 // len(wins)))
            ch = int(cw * 0.62)
            for wid, ws_num, app_cls, title in wins[:5]:
                col = QVBoxLayout(); col.setSpacing(6)
                card = QFrame(); card.setObjectName("WinCard"); card.setFixedSize(cw, ch)
                cl = QVBoxLayout(card); cl.setContentsMargins(8, 6, 8, 8); cl.setSpacing(4)

                cbar = QHBoxLayout(); cbar.setContentsMargins(4, 0, 0, 0)
                tlbl = QLabel(title[:36]); tlbl.setStyleSheet("color:#cbd5e1;font-size:11px;font-weight:bold;border:none;")
                xbtn = QPushButton("✕"); xbtn.setObjectName("CloseTabBtn"); xbtn.setFixedSize(28, 28)
                xbtn.setToolTip("Close Window")
                xbtn.clicked.connect(lambda _, w_id=wid: self.close_win_card(w_id))
                cbar.addWidget(tlbl); cbar.addStretch(); cbar.addWidget(xbtn)
                cl.addLayout(cbar)

                prev = QLabel(); prev.setAlignment(Qt.AlignmentFlag.AlignCenter)
                try:
                    pix = scr.grabWindow(int(wid, 16))
                    if not pix.isNull():
                        prev.setPixmap(pix.scaled(cw - 18, ch - 46, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                    else:
                        prev.setText(f"{app_cls}\n{title}")
                except Exception:
                    prev.setText(f"{app_cls}\n{title}")
                cl.addWidget(prev, 1)
                card.mousePressEvent = lambda _, w_id=wid, w_s=ws_num: self.focus_win(w_id, w_s)
                col.addWidget(card)

                badge = QPushButton(); badge.setFixedSize(42, 42)
                badge.setIcon(self.guess_icon(app_cls, title)); badge.setIconSize(QSize(32, 32))
                badge.setStyleSheet("background:#1e222a;border:2px solid #38bdf8;border-radius:21px;")
                badge.clicked.connect(lambda _, w_id=wid, w_s=ws_num: self.focus_win(w_id, w_s))
                col.addWidget(badge, alignment=Qt.AlignmentFlag.AlignCenter)
                self.mid.addLayout(col)

        self.mid.addStretch()
        peek = QFrame(); peek.setObjectName("NextWsPeek"); peek.setFixedSize(64, 380)
        pl = QVBoxLayout(peek); plbl = QLabel("WS\n＋"); plbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        plbl.setStyleSheet("color:#94a3b8;font-weight:bold;font-size:13px;border:none;")
        pl.addWidget(plbl)
        peek.mousePressEvent = lambda _: (subprocess.run(["wmctrl", "-s", str((cur_idx + 1) % ws_cnt)]), self.hide_smooth(restore=False))
        self.mid.addWidget(peek)

    def close_win_card(self, wid):
        subprocess.run(["wmctrl", "-i", "-c", wid], stderr=subprocess.DEVNULL)
        QTimer.singleShot(140, self.rebuild_cards)

    def guess_icon(self, app_cls, title):
        low = (app_cls + " " + title).lower()
        for k, icon_nm in (("chrome", "Chrome"), ("terminal", "Terminal"), ("photos", "Zoco Photos"), ("teams", "Zoco Teams"), ("word", "Zoco Word"), ("excel", "Zoco Excel"), ("powerpoint", "Zoco PowerPoint"), ("settings", "Zoco Settings"), ("files", "Files")):
            if k in low: return get_app_icon(icon_nm)
        return get_app_icon("ZocoOS AI")

    def toggle_overview(self):
        if self.isVisible():
            self.hide_smooth(restore=True)
        else:
            active_hex = subprocess.getoutput("xprop -root _NET_ACTIVE_WINDOW 2>/dev/null | awk '{print $5}'").strip()
            if active_hex and active_hex != "0x0":
                self.prev_wid = active_hex
            self.search.clear()
            self.rebuild_cards()
            g = QApplication.primaryScreen().geometry()
            start_g = QRect(g.x(), g.y() + 26, g.width(), g.height())
            self.setGeometry(start_g)
            self.setWindowOpacity(0.0)
            self.show(); self.raise_(); self.activateWindow(); self.search.setFocus()
            self.anim_grp.stop()
            self.anim_op.setStartValue(0.0); self.anim_op.setEndValue(1.0)
            self.anim_geo.setStartValue(start_g); self.anim_geo.setEndValue(g)
            self.anim_grp.start()

    def hide_smooth(self, restore=True):
        self.hide()
        if restore and self.prev_wid:
            subprocess.Popen(["wmctrl", "-i", "-a", self.prev_wid])
            subprocess.Popen(["wmctrl", "-i", "-r", self.prev_wid, "-b", "add,maximized_vert,maximized_horz"])

    def focus_win(self, wid, ws_num):
        self.hide()
        subprocess.run(["wmctrl", "-s", str(ws_num - 1)], stderr=subprocess.DEVNULL)
        subprocess.Popen(["wmctrl", "-i", "-a", wid])

    def filter_apps(self, txt):
        q = txt.lower().strip()
        for nm, _, b in self.dock_btns:
            b.setVisible(not q or q in nm.lower())

    def launch_first_match(self):
        q = self.search.text().lower().strip()
        for nm, cmd, _ in self.dock_btns:
            if q in nm.lower():
                subprocess.Popen(cmd, shell=True); self.hide(); return

    def mousePressEvent(self, e):
        self.hide_smooth(restore=True)

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key.Key_Escape, Qt.Key.Key_F12, Qt.Key.Key_Super_L, Qt.Key.Key_Super_R):
            self.hide_smooth(restore=True)
        else:
            super().keyPressEvent(e)

if __name__ == "__main__":
    if os.path.exists("/tmp/zoco_combo_used") and (time.time() - os.path.getmtime("/tmp/zoco_combo_used")) < 0.5:
        sys.exit(0)
    if os.path.exists(LOCK_FILE):
        try:
            pid = int(open(LOCK_FILE).read().strip())
            os.kill(pid, signal.SIGUSR1)
            sys.exit(0)
        except Exception:
            pass
    open(LOCK_FILE, "w").write(str(os.getpid()))
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    ov = ZocoOverviewDaemon()
    signal.signal(signal.SIGUSR1, lambda *_: ov.toggle_overview())
    tm = QTimer(); tm.timeout.connect(lambda: None); tm.start(40)
    if "--daemon" not in sys.argv:
        ov.toggle_overview()
    sys.exit(app.exec())
