import sys, os, signal, subprocess
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import QApplication, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon, QPixmap

LOCK_FILE = "/tmp/zoco_alttab.lock"
BASE = os.path.expanduser("~/ZocoOS-UI")

def get_icon_pix(app_cls, title, sz=44):
    low = (app_cls + " " + title).lower()
    name = "ZocoOS AI"
    for k, icon_nm in (("chrome", "Chrome"), ("terminal", "Terminal"), ("mail", "Zoco Mail"), ("teams", "Zoco Teams"), ("word", "Zoco Word"), ("excel", "Zoco Excel"), ("powerpoint", "Zoco PowerPoint"), ("settings", "Zoco Settings"), ("files", "Files")):
        if k in low:
            name = icon_nm; break
    for ext in ("png", "svg"):
        p = os.path.join(BASE, "icons", f"{name}.{ext}")
        if os.path.isfile(p):
            return QIcon(p).pixmap(sz, sz)
    return QIcon.fromTheme("application-x-executable").pixmap(sz, sz)

class FuturisticAltTab(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ZocoAltTab")
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.wins = list()
        raw = subprocess.getoutput("wmctrl -lx 2>/dev/null")
        for line in raw.splitlines():
            parts = line.split(None, 4)
            if len(parts) < 5: continue
            wid, ws, wcls, host, title = parts
            if any(k in wcls.lower() or k in title.lower() for k in ("zoco_qt_desktop", "zocodesktop", "zocoalttab", "zoco_alttab", "zocooverview")) or ws == "-1":
                continue
            self.wins.append((wid, int(ws) + 1 if ws.isdigit() else 1, wcls.split(".").pop(), title))

        self.idx = 1 if len(self.wins) > 1 else 0
        self.cards = list()

        root = QVBoxLayout(self); root.setContentsMargins(10, 10, 10, 10)
        shell = QFrame()
        shell.setStyleSheet("QFrame{background:rgba(9,13,24,0.95);border:2px solid #38bdf8;border-radius:24px;}")
        sl = QVBoxLayout(shell); sl.setContentsMargins(24, 18, 24, 20); sl.setSpacing(14)

        top = QHBoxLayout()
        hdr = QLabel("◈  ZOCO NEURAL TASK SWITCHER")
        hdr.setStyleSheet("color:#38bdf8;font-size:12px;font-weight:bold;letter-spacing:1.5px;border:none;background:transparent;")
        hint = QLabel("Tab / Arrows: Cycle   •   Release Alt / Enter: Focus   •   Esc: Cancel")
        hint.setStyleSheet("color:#94a3b8;font-size:11px;border:none;background:transparent;")
        top.addWidget(hdr); top.addStretch(); top.addWidget(hint)
        sl.addLayout(top)

        row = QHBoxLayout(); row.setSpacing(16)
        if not self.wins:
            empty = QLabel("No open application windows on any workspace")
            empty.setStyleSheet("color:#94a3b8;font-size:14px;padding:28px 40px;border:none;background:transparent;")
            row.addWidget(empty)
        else:
            for i, (wid, ws_num, app_cls, title) in enumerate(self.wins[:7]):
                c = QFrame(); c.setFixedSize(210, 155)
                cl = QVBoxLayout(c); cl.setContentsMargins(12, 10, 12, 12); cl.setSpacing(8)

                badge_row = QHBoxLayout()
                ws_pill = QLabel(f"WS {ws_num}")
                ws_pill.setStyleSheet("background:rgba(56,189,248,0.2);color:#38bdf8;border-radius:8px;padding:2px 8px;font-size:10px;font-weight:bold;border:none;")
                cls_lbl = QLabel(app_cls[:14])
                cls_lbl.setStyleSheet("color:#94a3b8;font-size:10px;font-weight:bold;border:none;background:transparent;")
                badge_row.addWidget(ws_pill); badge_row.addStretch(); badge_row.addWidget(cls_lbl)

                ico_lbl = QLabel(); ico_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                ico_lbl.setPixmap(get_icon_pix(app_cls, title, 48))
                ico_lbl.setStyleSheet("border:none;background:transparent;")

                t_lbl = QLabel(title[:38]); t_lbl.setWordWrap(True); t_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                t_lbl.setStyleSheet("color:#f8fafc;font-size:12px;font-weight:bold;border:none;background:transparent;")

                cl.addLayout(badge_row); cl.addWidget(ico_lbl); cl.addWidget(t_lbl); cl.addStretch()
                c.mousePressEvent = lambda _, k=i: self.pick_and_go(k)
                row.addWidget(c); self.cards.append(c)

        sl.addLayout(row)
        root.addWidget(shell)
        self.update_cards()

    def update_cards(self):
        for i, c in enumerate(self.cards):
            if i == self.idx:
                c.setStyleSheet("QFrame{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 rgba(37,99,235,0.62),stop:1 rgba(139,92,246,0.62));border:2px solid #38bdf8;border-radius:18px;}")
            else:
                c.setStyleSheet("QFrame{background:rgba(22,30,46,0.82);border:1px solid #2d3748;border-radius:18px;}")

    def step_next(self):
        if self.cards:
            self.idx = (self.idx + 1) % len(self.cards)
            self.update_cards()

    def step_prev(self):
        if self.cards:
            self.idx = (self.idx - 1) % len(self.cards)
            self.update_cards()

    def pick_and_go(self, k):
        self.idx = k
        self.activate_selected()

    def activate_selected(self):
        if self.wins and 0 <= self.idx < len(self.wins):
            wid, ws_num, _, _ = self.wins[self.idx]
            subprocess.run(["wmctrl", "-s", str(ws_num - 1)], stderr=subprocess.DEVNULL)
            subprocess.Popen(["wmctrl", "-i", "-a", wid])
        self.cleanup_and_quit()

    def keyPressEvent(self, e):
        k = e.key()
        if k in (Qt.Key.Key_Tab, Qt.Key.Key_Right):
            self.step_next()
        elif k in (Qt.Key.Key_Backtab, Qt.Key.Key_Left):
            self.step_prev()
        elif k in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.activate_selected()
        elif k == Qt.Key.Key_Escape:
            self.cleanup_and_quit()

    def keyReleaseEvent(self, e):
        if e.key() == Qt.Key.Key_Alt and self.wins:
            self.activate_selected()

    def cleanup_and_quit(self):
        try:
            if os.path.exists(LOCK_FILE): os.remove(LOCK_FILE)
        except Exception:
            pass
        self.close()
        QApplication.quit()

if __name__ == "__main__":
    if os.path.exists(LOCK_FILE):
        try:
            old_pid = int(open(LOCK_FILE).read().strip())
            os.kill(old_pid, signal.SIGUSR1)
            sys.exit(0)
        except Exception:
            pass

    open(LOCK_FILE, "w").write(str(os.getpid()))
    app = QApplication(sys.argv)
    w = FuturisticAltTab()
    signal.signal(signal.SIGUSR1, lambda *_: w.step_next())
    tm = QTimer(); tm.timeout.connect(lambda: None); tm.start(100)
    w.adjustSize()
    geo = app.primaryScreen().geometry()
    w.move((geo.width() - w.width()) // 2, (geo.height() - w.height()) // 2)
    w.show(); w.raise_(); w.activateWindow(); w.setFocus()
    rc = app.exec()
    if os.path.exists(LOCK_FILE):
        try: os.remove(LOCK_FILE)
        except Exception: pass
    sys.exit(rc)
