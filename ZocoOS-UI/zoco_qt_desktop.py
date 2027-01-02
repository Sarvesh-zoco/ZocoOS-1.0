from zoco_ctx_and_widgets import NetWeatherWidget, ClipVaultWidget, show_upgraded_desktop_menu
from zoco_ios_library import IOSAppLibrary, ensure_protected_apps
import sys, os, json, time, subprocess, threading, urllib.request
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QFrame, QLabel, QPushButton,
                             QToolButton, QTextEdit, QLineEdit, QHBoxLayout, QVBoxLayout,
                             QMenu, QRubberBand, QSlider, QCalendarWidget, QFileDialog, QCheckBox, QListWidget, QListWidgetItem)
from PyQt6.QtCore import Qt, QTimer, QSize
from PyQt6.QtGui import QPixmap, QIcon, QKeySequence, QShortcut

HOME = os.path.expanduser("~")
UI = os.path.join(HOME, "ZocoOS-UI")
ICONS = os.path.join(UI, "icons")
STATE = os.path.join(UI, "desktop_state.json")

CMD_MAP = {
    "open_terminal": "/usr/local/bin/zoco-terminal",
    "open_files": f"python3 {UI}/zoco_apps_qt.py files",
    "open_editor": f"python3 {UI}/zoco_apps_qt.py studio",
    "open_task_mgr": f"python3 {UI}/zoco_sys_apps.py task",
    "open_app_mgr": f"python3 {UI}/zoco_sys_apps.py apps",
    "open_word": f"python3 {UI}/zoco_word_pro.py",
    "open_excel": f"python3 {UI}/zoco_excel_pro.py",
    "open_ppt": f"python3 {UI}/zoco_ppt_pro.py",
    "open_mail": "/usr/local/bin/google-chrome",
    "open_teams": f"python3 {UI}/zoco_teams_pro.py",
    "open_ai": f"python3 {UI}/zoco_media_ai.py ai",
    "open_settings": f"python3 {UI}/zoco_settings_qt.py",
}


def get_zoco_battery_str():
    import glob
    bats = sorted(glob.glob("/sys/class/power_supply/BAT*"))
    acs = sorted(glob.glob("/sys/class/power_supply/AC*")) + sorted(glob.glob("/sys/class/power_supply/ADP*"))
    ac_online = any(os.path.exists(f"{a}/online") and open(f"{a}/online").read().strip() == "1" for a in acs)
    if not bats:
        return "⚡ AC Power" if ac_online else "🔌 AC"
    b = bats[0]
    cap = open(f"{b}/capacity").read().strip() if os.path.exists(f"{b}/capacity") else "100"
    st = open(f"{b}/status").read().strip() if os.path.exists(f"{b}/status") else ""
    if st == "Charging" or (ac_online and st not in ("Discharging", "Full")):
        return f"⚡ {cap}% Charging"
    elif st == "Full" or ac_online:
        return f"⚡ {cap}% Plugged In"
    return f"🔋 {cap}%"


def get_futuristic_bat_style():
    import glob
    bats = sorted(glob.glob("/sys/class/power_supply/BAT*"))
    acs = sorted(glob.glob("/sys/class/power_supply/AC*")) + sorted(glob.glob("/sys/class/power_supply/ADP*"))
    ac_on = any(os.path.exists(f"{a}/online") and open(f"{a}/online").read().strip() == "1" for a in acs)
    if not bats:
        return ("⚡ AC POWER", "background:#091e2c;color:#38bdf8;border:1px solid #38bdf8;border-radius:10px;padding:3px 10px;font-size:11px;font-weight:bold;")
    b = bats[0]
    cap_s = open(f"{b}/capacity").read().strip() if os.path.exists(f"{b}/capacity") else "100"
    cap = int(cap_s) if cap_s.isdigit() else 100
    st = open(f"{b}/status").read().strip() if os.path.exists(f"{b}/status") else ""
    if st == "Charging" or (ac_on and st not in ("Discharging", "Full")):
        return (f"⚡ {cap}% CHARGING", "background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #064e3b,stop:1 #0f766e);color:#6ee7b7;border:1px solid #10b981;border-radius:10px;padding:3px 11px;font-size:11px;font-weight:bold;")
    if st == "Full" or ac_on:
        return (f"⚡ {cap}% PLUGGED", "background:#0c1f33;color:#38bdf8;border:1px solid #38bdf8;border-radius:10px;padding:3px 10px;font-size:11px;font-weight:bold;")
    if cap <= 15:
        return (f"🪫 {cap}% LOW", "background:#2a1218;color:#fca5a5;border:1px solid #ef4444;border-radius:10px;padding:3px 10px;font-size:11px;font-weight:bold;")
    if cap <= 30:
        return (f"🔋 {cap}%", "background:#271c0c;color:#fcd34d;border:1px solid #f59e0b;border-radius:10px;padding:3px 10px;font-size:11px;font-weight:bold;")
    return (f"🔋 {cap}%", "background:#0f172a;color:#38bdf8;border:1px solid rgba(56,189,248,0.55);border-radius:10px;padding:3px 10px;font-size:11px;font-weight:bold;")

def get_icon(name):
    p = os.path.join(ICONS, f"{name}.png")
    if os.path.isfile(p): return QIcon(p)
    if name == "Chrome":
        for cp in ["/usr/share/icons/hicolor/48x48/apps/google-chrome.png", "/usr/share/pixmaps/google-chrome.png"]:
            if os.path.isfile(cp): return QIcon(cp)
    return QIcon.fromTheme("applications-system")


class SelectionOverlay(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.setGeometry(parent.rect())
        self.sel_rect=None
        self.hide()
    def paintEvent(self, e):
        if self.sel_rect and not self.sel_rect.isNull():
            from PyQt6.QtGui import QPainter, QColor, QPen
            p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setBrush(QColor(56, 189, 248, 52))
            p.setPen(QPen(QColor(56, 189, 248, 235), 2))
            p.drawRoundedRect(self.sel_rect, 8, 8)

class DragTile(QToolButton):
    def __init__(self, item, parent):
        super().__init__(parent); self.item, self.drag_pos, self.moved = item, None, False
        self.setText(item["name"]); self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        self.setIcon(get_icon(item["name"])); self.setIconSize(QSize(44, 44))
        self.setFixedSize(112, 96); self.move(26 + item.get("gx", 0) * 124, 54 + item.get("gy", 0) * 108)
        c = item.get("color", "#38bdf8")
        self.setStyleSheet(f"QToolButton{{background:rgba(24,24,27,0.72);border:1px solid rgba(255,255,255,0.12);border-radius:16px;color:#f8fafc;font-size:11px;font-weight:bold;padding:6px;}}QToolButton:hover{{background:rgba(30,41,59,0.92);border:1px solid {c};}}")
    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = e.globalPosition().toPoint() - self.pos(); self.moved = False
        super().mousePressEvent(e)
    def mouseMoveEvent(self, e):
        if self.drag_pos and e.buttons() & Qt.MouseButton.LeftButton:
            np = e.globalPosition().toPoint() - self.drag_pos
            if (np - self.pos()).manhattanLength() > 4: self.moved = True; self.move(np)
    def mouseReleaseEvent(self, e):
        if self.drag_pos:
            if not self.moved:
                raw = self.item["cmd"]
                subprocess.Popen(CMD_MAP.get(raw, raw), shell=True)
            else:
                self.item["gx"] = max(0, round((self.x() - 26) / 124))
                self.item["gy"] = max(0, round((self.y() - 54) / 108))
                self.move(26 + self.item["gx"] * 124, 54 + self.item["gy"] * 108)
                self.parent().parent().save_all()
        self.drag_pos = None; super().mouseReleaseEvent(e)

class DragNote(QFrame):
    def __init__(self, parent, pos):
        super().__init__(parent); self.drag_pos = None; self.setFixedSize(245, 195); self.move(*pos)
        self.setStyleSheet("QFrame{background:rgba(24,24,27,0.78);border:1px solid rgba(56,189,248,0.45);border-radius:16px;}")
        l = QVBoxLayout(self); l.setContentsMargins(12, 8, 12, 10)
        hdr = QLabel("📌 Sticky Note"); hdr.setStyleSheet("color:#38bdf8;font-weight:bold;border:none;background:transparent;")
        self.ed = QTextEdit(); self.ed.setStyleSheet("background:transparent;color:#f3f4f6;border:none;font-size:12px;")
        np = os.path.join(UI, "notes.txt")
        if os.path.exists(np): self.ed.setPlainText(open(np).read())
        self.ed.textChanged.connect(lambda: open(np, "w").write(self.ed.toPlainText()))
        l.addWidget(hdr); l.addWidget(self.ed)
    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton: self.drag_pos = e.globalPosition().toPoint() - self.pos()
    def mouseMoveEvent(self, e):
        if self.drag_pos and e.buttons() & Qt.MouseButton.LeftButton:
            self.move(e.globalPosition().toPoint() - self.drag_pos); self.parent().parent().save_all()

class ZocoDesktop(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.zen, self.zen_sec, self.wx = False, 1500, "Chennai 30°C"
        self.cv = QWidget(); self.cv.setStyleSheet("background:#121212;color:#f3f4f6;font-family:Sans;"); self.setCentralWidget(self.cv)
        self.bg = QLabel(self.cv); self.bg.setScaledContents(True); self.load_wp()

        self.bar = QFrame(); self.bar.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.BypassWindowManagerHint); self.bar.setStyleSheet("background:rgba(18,18,18,0.92);border-bottom:1px solid #1f2937;")
        bl = QHBoxLayout(self.bar); bl.setContentsMargins(12, 0, 12, 0); bl.setSpacing(8)
        self.act_b = QPushButton("Activities"); self.act_b.setStyleSheet("QPushButton{color:#f3f4f6;font-weight:bold;border:none;padding:4px 10px;border-radius:8px;}QPushButton:hover{background:#1e293b;}")
        self.act_b.clicked.connect(lambda: subprocess.Popen(["python3", "/home/sarvam/ZocoOS-UI/zoco_overview.py"]))
        apps_b = QPushButton("📱 App Library"); apps_b.setStyleSheet("background:#1e2330;color:#c084fc;border-radius:10px;padding:3px 9px;font-weight:bold;"); apps_b.clicked.connect(lambda: self.toggle_top_pop(self.ios_lib, 0, 40, 365, QApplication.primaryScreen().geometry().height()-44, self.ios_lib.rebuild))
        lock_b = QPushButton("🔒"); lock_b.setStyleSheet("background:#1e2330;color:#fbbf24;border-radius:10px;padding:3px 8px;font-weight:bold;"); lock_b.clicked.connect(self.lock_os)
        self.zen_b = QPushButton("👁 Zen: OFF"); self.zen_b.setStyleSheet("background:#1a1f2c;color:#c084fc;border:1px solid #a855f7;border-radius:10px;padding:3px 9px;font-size:11px;font-weight:bold;")
        self.zen_b.clicked.connect(self.toggle_zen)
        self.clk = QPushButton(); self.clk.setStyleSheet("background:#1e293b;color:#38bdf8;border:1px solid #38bdf8;border-radius:12px;padding:2px 14px;font-weight:bold;font-size:12px;")
        self.clk.clicked.connect(lambda: self.toggle_top_pop(self.cal_pop, (QApplication.primaryScreen().geometry().width()-360)//2, 42, 360, 340))
        self.hud_lbl = QLabel(f"{get_zoco_battery_str()}  •  Chennai"); self.hud_lbl.setStyleSheet("color:#94a3b8;font-size:11px;font-weight:bold;border:none;")
        self.ram = QLabel(); self.ram.setStyleSheet("color:#9ca3af;font-size:11px;font-weight:bold;border:none;")
        self.bat_pill = QLabel(); bt, bs = get_futuristic_bat_style(); self.bat_pill.setText(bt); self.bat_pill.setStyleSheet(bs)
        wg_b = QPushButton("🧩 Widgets"); wg_b.setStyleSheet("background:#1a1f2c;color:#34d399;border:1px solid #10b981;border-radius:8px;padding:3px 8px;font-size:11px;font-weight:bold;"); wg_b.clicked.connect(lambda: self.toggle_top_pop(self.wg_pop, QApplication.primaryScreen().geometry().width()-315, 42, 290, 360))
        cc_b = QPushButton("🎛 Control"); cc_b.setStyleSheet("background:#1a1f2c;color:#38bdf8;border:1px solid #38bdf8;border-radius:8px;padding:3px 8px;font-size:11px;font-weight:bold;")
        cc_b.clicked.connect(lambda: self.toggle_top_pop(self.cc, QApplication.primaryScreen().geometry().width()-285, 42, 270, 330))
        pwr = QPushButton("⏻"); pwr.setStyleSheet("background:#2a1218;color:#fca5a5;border:1px solid #ef4444;border-radius:8px;padding:3px 9px;font-weight:bold;")
        pwr.clicked.connect(self.show_power_menu)
        bl.addWidget(self.act_b); bl.addWidget(apps_b); bl.addWidget(lock_b); bl.addWidget(self.zen_b);
        self.ws_box = QHBoxLayout(); self.ws_box.setSpacing(4)
        self.ws_btns = []
        self.add_ws_btn = QPushButton("＋"); self.add_ws_btn.setToolTip("Add New Workspace")
        self.add_ws_btn.setStyleSheet("background:#1e293b;color:#38bdf8;border:1px solid #38bdf8;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;")
        self.add_ws_btn.clicked.connect(self.add_workspace)
        bl.addLayout(self.ws_box); bl.addWidget(self.add_ws_btn)
        for _ in range(2): self.add_workspace(switch_to=False)
        self.switch_ws(0)
        bl.addStretch(); self.clk.setParent(self.bar); sw = QApplication.primaryScreen().geometry().width(); self.clk.setGeometry((sw - 176) // 2, 3, 176, 26); self.clk.raise_()
        wifi_b = QPushButton("📶 Wi-Fi"); wifi_b.setStyleSheet("background:#1a1f2c;color:#34d399;border:1px solid #10b981;border-radius:8px;padding:3px 9px;font-size:11px;font-weight:bold;")
        wifi_b.clicked.connect(lambda: self.toggle_top_pop(self.wifi_pop, QApplication.primaryScreen().geometry().width()-395, 42, 310, 340, self.scan_mini_wifi))
        notif_b = QPushButton("🔔"); notif_b.setStyleSheet("background:#1a1f2c;color:#fbbf24;border:1px solid #f59e0b;border-radius:8px;padding:3px 9px;font-size:11px;font-weight:bold;")
        notif_b.clicked.connect(lambda: self.toggle_top_pop(self.notif_pop, QApplication.primaryScreen().geometry().width()-345, 42, 300, 260))
        bl.addWidget(self.ram); bl.addWidget(self.bat_pill); bl.addWidget(wifi_b); bl.addWidget(notif_b); bl.addWidget(wg_b); bl.addWidget(cc_b); bl.addWidget(pwr)


        # Interactive Notification Center & Settings Popover
        self.notif_cfg_p = os.path.join(UI, "notif_settings.json")
        self.notif_cfg = json.load(open(self.notif_cfg_p)) if os.path.exists(self.notif_cfg_p) else {"system": True, "wifi": True, "battery": True, "dnd": False}
        self.notif_pop = QFrame(self.cv)
        sw_n = QApplication.primaryScreen().geometry().width()
        self.notif_pop.setGeometry(sw_n - 320, 38, 300, 260)
        self.notif_pop.setStyleSheet("QFrame{background:rgba(15,23,42,0.96);border:1px solid #f59e0b;border-radius:16px;color:#f8fafc;}QCheckBox{color:#e2e8f0;font-size:12px;font-weight:bold;spacing:8px;border:none;background:transparent;}")
        self.notif_pop.hide()
        nl = QVBoxLayout(self.notif_pop); nl.setContentsMargins(14, 12, 14, 12); nl.setSpacing(8)
        nhdr = QLabel("🔔 Notifications & Alerts"); nhdr.setStyleSheet("color:#fbbf24;font-weight:bold;font-size:13px;border:none;background:transparent;")
        nl.addWidget(nhdr)
        for key, label in (("system", "System & App Notifications"), ("wifi", "Wi-Fi & Network Alerts"), ("battery", "Battery & Charging Alerts"), ("dnd", "🌙 Do Not Disturb (Mute All)")):
            cb = QCheckBox(label); cb.setChecked(bool(self.notif_cfg.get(key, True if key != "dnd" else False)))
            cb.toggled.connect(lambda v, k=key: (self.notif_cfg.update({k: v}), json.dump(self.notif_cfg, open(self.notif_cfg_p, "w"), indent=2)))
            nl.addWidget(cb)
        ns_btn = QPushButton("⚙ Open Notification Settings"); ns_btn.setStyleSheet("background:#1e293b;color:#38bdf8;border:1px solid #38bdf8;border-radius:8px;padding:6px;font-weight:bold;font-size:11px;")
        ns_btn.clicked.connect(lambda: (self.notif_pop.hide(), subprocess.Popen(["python3", f"{UI}/zoco_settings_qt.py"])))
        nl.addWidget(ns_btn)

        cfg_p = os.path.join(UI, "apps.json")
        self.apps = json.load(open(cfg_p)) if os.path.exists(cfg_p) else []
        if not any(i["name"] == "ZocoOS AI" for i in self.apps):
            self.apps.append({"name": "ZocoOS AI", "icon": "ZocoOS AI", "color": "#c084fc", "cmd": "open_ai", "gx": 1, "gy": 3})
        st = json.load(open(STATE)) if os.path.exists(STATE) else {}
        ensure_protected_apps(self.apps)
        self.tiles = [DragTile(it, self.cv) for it in self.apps]
        self.note = DragNote(self.cv, st.get("note_pos", [960, 60]))

        self.bdock = QFrame(self.cv); self.bdock.setStyleSheet("background:rgba(20,24,34,0.88);border:1px solid #38bdf8;border-radius:20px;")
        bdl = QHBoxLayout(self.bdock); bdl.setContentsMargins(12, 5, 12, 5); bdl.setSpacing(8)
        for it in self.apps:
            b = QPushButton(); b.setIcon(get_icon(it["name"])); b.setIconSize(QSize(32, 32)); b.setToolTip(it["name"])
            b.setStyleSheet("QPushButton{background:transparent;border:none;padding:4px;border-radius:10px;}QPushButton:hover{background:rgba(255,255,255,0.14);}")
            b.clicked.connect(lambda _, cmd=it["cmd"]: self.run_cmd(cmd)); bdl.addWidget(b)
        wb = QPushButton("🪟"); wb.setToolTip("Restore Minimized Windows"); wb.setStyleSheet("color:#38bdf8;font-size:18px;background:transparent;border:none;padding:4px;")
        wb.clicked.connect(self.restore_wins); bdl.addWidget(wb)

        self.cal_pop = QFrame(self.cv); self.cal_pop.hide(); self.cal_pop.setStyleSheet("background:rgba(18,21,30,0.96);border:1px solid #38bdf8;border-radius:18px;padding:10px;")
        cpl = QVBoxLayout(self.cal_pop); cal = QCalendarWidget(); cal.setStyleSheet("background:#151923;color:white;"); cpl.addWidget(cal)
        ci = QLineEdit(); ci.setPlaceholderText("Quick Calculator (e.g. 1250 * 1.18) & Enter..."); ci.setStyleSheet("background:#1e293b;color:white;padding:7px;border-radius:8px;")
        co = QLabel("= 0"); co.setStyleSheet("color:#34d399;font-weight:bold;font-size:13px;")
        ci.returnPressed.connect(lambda: co.setText(f"= {eval(ci.text(), {'__builtins__':None}, {})}")); cpl.addWidget(ci); cpl.addWidget(co)

        self.cc = QFrame(self.cv); self.cc.hide(); self.cc.setStyleSheet("background:rgba(21,25,35,0.96);border:1px solid #38bdf8;border-radius:16px;padding:10px;")
        ccl = QVBoxLayout(self.cc); ccl.setSpacing(8)
        ccl.addWidget(QLabel("☀️ Display Brightness")); bs = QSlider(Qt.Orientation.Horizontal); bs.setRange(15, 100); bs.setValue(85)
        bs.valueChanged.connect(lambda v: subprocess.Popen(["brightnessctl", "set", f"{v}%"])); ccl.addWidget(bs)
        for lbl, cmd in [("📶 Wi-Fi Settings", f"python3 {UI}/zoco_settings_qt.py Wi-Fi"), ("ᛒ Bluetooth", f"python3 {UI}/zoco_settings_qt.py Bluetooth"), ("📋 ClipVault", f"python3 {UI}/zoco_extras_qt.py"), ("ℹ️ About ZocoOS", f"python3 {UI}/zoco_about_qt.py")]:
            btn = QPushButton(lbl); btn.setStyleSheet("background:#1e293b;padding:9px 12px;border-radius:10px;text-align:left;font-weight:bold;")
            btn.clicked.connect(lambda _, c=cmd: (self.cc.hide(), subprocess.Popen(c, shell=True))); ccl.addWidget(btn)

        self.ov = QFrame(self.cv); self.ov.hide(); self.ov.setStyleSheet("background:rgba(9,11,16,0.92);")
        ol = QVBoxLayout(self.ov); ol.setAlignment(Qt.AlignmentFlag.AlignCenter); ol.setSpacing(20)
        sb = QLineEdit(); sb.setFixedWidth(440); sb.setPlaceholderText("🔍 Spotlight Search: Type app name & press Enter...")
        sb.setStyleSheet("background:#1e293b;color:white;border:1px solid #38bdf8;border-radius:16px;padding:12px;font-size:15px;")
        sb.returnPressed.connect(lambda: [self.run_cmd(i["cmd"]) for i in self.apps if sb.text().lower() in i["name"].lower()][:1] and self.ov.hide())
        ol.addWidget(sb, alignment=Qt.AlignmentFlag.AlignCenter)
        ws_row = QHBoxLayout(); ws_row.setSpacing(16)
        for n in range(1, 5):
            wbtn = QPushButton(f"🖥️ Workspace {n}"); wbtn.setFixedSize(180, 110)
            wbtn.setStyleSheet("QPushButton{background:#151923;border:1px solid #334155;border-radius:16px;font-weight:bold;}QPushButton:hover{border:2px solid #38bdf8;}")
            wbtn.clicked.connect(lambda _, i=n-1: (self.switch_ws(i), self.ov.hide())); ws_row.addWidget(wbtn)
        ol.addLayout(ws_row)

        QShortcut(QKeySequence("Alt+Space"), self, activated=lambda: subprocess.Popen(["python3", "/home/sarvam/ZocoOS-UI/zoco_overview.py"]))
        self.hud = QFrame(self.cv); self.hud.setStyleSheet("background:rgba(18,18,18,0.68);border:1px solid #38bdf8;border-radius:14px;")
        hl = QHBoxLayout(self.hud); hl.setContentsMargins(12, 6, 12, 6); hl.addWidget(self.hud_lbl)
        self.lock_ov = QFrame(self.cv); self.lock_ov.setStyleSheet("background:rgba(10,12,18,0.94);"); self.lock_ov.hide()
        ll = QVBoxLayout(self.lock_ov); ll.setAlignment(Qt.AlignmentFlag.AlignCenter); ll.setSpacing(14)
        self.lclk = QLabel(time.strftime("%I:%M")); self.lclk.setStyleSheet("font-size:64px;font-weight:bold;color:#38bdf8;background:transparent;"); ll.addWidget(self.lclk, alignment=Qt.AlignmentFlag.AlignCenter)
        self.lpin = QLineEdit(); self.lpin.setEchoMode(QLineEdit.EchoMode.Password); self.lpin.setPlaceholderText("Enter PIN (1234 or 20123623) & Press Enter"); self.lpin.setFixedWidth(290); self.lpin.setStyleSheet("background:#1e2330;color:white;padding:10px;border:1px solid #38bdf8;border-radius:12px;font-size:14px;")
        self.lpin.returnPressed.connect(lambda: (self.lock_ov.hide(), self.lpin.clear()) if self.lpin.text() in ("1234", "20123623") else self.lpin.clear()); ll.addWidget(self.lpin, alignment=Qt.AlignmentFlag.AlignCenter)
        self.extra_notes = []
        self.wg_pop = QFrame(self.cv); self.wg_pop.hide()
        self.wg_pop.setStyleSheet("QFrame{background:rgba(17,24,39,0.96);border:1px solid #10b981;border-radius:16px;padding:12px;}QCheckBox{color:#f8fafc;font-weight:bold;font-size:12px;spacing:8px;}")
        wgl = QVBoxLayout(self.wg_pop); wgl.setSpacing(8)
        whdr = QLabel("🧩 Desktop Widgets & Toggles"); whdr.setStyleSheet("color:#34d399;font-weight:bold;font-size:13px;border:none;"); wgl.addWidget(whdr)

        self.wg_ws_box = QVBoxLayout(); self.wg_ws_box.setSpacing(6); wgl.addLayout(self.wg_ws_box)
        for idx in range(len(self.ws_btns)):
            cb = QCheckBox(f"Show Workspace Tab WS {idx+1}"); cb.setChecked(True)
            cb.toggled.connect(lambda v, i=idx: self.ws_btns[i].setVisible(v))
            self.wg_ws_box.addWidget(cb)

        cb_note = QCheckBox("Show Main Sticky Note"); cb_note.setChecked(True)
        cb_note.toggled.connect(lambda v: self.note.setVisible(v)); wgl.addWidget(cb_note)

        add_nb = QPushButton("＋ Add Extra Sticky Note"); add_nb.setStyleSheet("background:#059669;color:white;padding:7px;border-radius:8px;font-weight:bold;")
        add_nb.clicked.connect(self.add_extra_note); wgl.addWidget(add_nb)

        cb_hud = QCheckBox("Show Weather & Battery Pill"); cb_hud.setChecked(True)
        cb_hud.toggled.connect(lambda v: self.hud.setVisible(v)); wgl.addWidget(cb_hud)

        cb_dock = QCheckBox("Show Bottom App Dock"); cb_dock.setChecked(True)
        cb_dock.toggled.connect(lambda v: self.bdock.setVisible(v)); wgl.addWidget(cb_dock)

        cb_net = QCheckBox("Show Network & Weather Card"); cb_net.setChecked(True)
        cb_net.toggled.connect(lambda v: self.net_wx.setVisible(v)); wgl.addWidget(cb_net)

        cb_clip = QCheckBox("Show Quick Clipboard HUD"); cb_clip.setChecked(True)
        cb_clip.toggled.connect(lambda v: self.clip_w.setVisible(v)); wgl.addWidget(cb_clip)

        cb_tiles = QCheckBox("Show Desktop App Icons"); cb_tiles.setChecked(True)
        cb_tiles.toggled.connect(lambda v: [t.setVisible(v) for t in self.tiles]); wgl.addWidget(cb_tiles)

        self.ios_lib = IOSAppLibrary(self.cv, self.apps, get_icon, self.run_cmd, self.save_all); self.ios_lib.hide()

        self.wifi_pop = QFrame(None); self.wifi_pop.hide()
        self.wifi_pop.setStyleSheet("QFrame{background:rgba(15,23,42,0.98);border:1px solid #10b981;border-radius:16px;color:#f8fafc;}QListWidget{background:#0b1120;border:1px solid #1e293b;border-radius:10px;padding:4px;font-size:12px;}QListWidget::item{padding:7px;border-radius:6px;}QListWidget::item:selected{background:#059669;color:white;}")
        mwl = QVBoxLayout(self.wifi_pop); mwl.setContentsMargins(12,10,12,10); mwl.setSpacing(8)
        mwh = QHBoxLayout(); mwt = QLabel("📶 Wi-Fi Networks"); mwt.setStyleSheet("color:#34d399;font-weight:bold;font-size:13px;border:none;background:transparent;")
        mwr = QPushButton("🔄"); mwr.setFixedSize(30,26); mwr.setStyleSheet("background:#1e293b;color:#38bdf8;border:1px solid #38bdf8;border-radius:7px;font-weight:bold;"); mwr.clicked.connect(self.scan_mini_wifi)
        mwh.addWidget(mwt); mwh.addStretch(); mwh.addWidget(mwr); mwl.addLayout(mwh)
        self.mw_list = QListWidget(); self.mw_list.itemClicked.connect(self.on_mini_wifi_sel); mwl.addWidget(self.mw_list, 1)
        mwp = QHBoxLayout()
        self.mw_pw = QLineEdit(); self.mw_pw.setEchoMode(QLineEdit.EchoMode.Password); self.mw_pw.setPlaceholderText("Select network..."); self.mw_pw.setStyleSheet("background:#1e293b;color:white;border:1px solid #334155;border-radius:8px;padding:6px;font-size:12px;")
        mwe = QPushButton("👁"); mwe.setFixedSize(32,28); mwe.setStyleSheet("background:#1e293b;color:#38bdf8;border:1px solid #38bdf8;border-radius:8px;"); mwe.clicked.connect(lambda: (self.mw_pw.setEchoMode(QLineEdit.EchoMode.Normal if self.mw_pw.echoMode()==QLineEdit.EchoMode.Password else QLineEdit.EchoMode.Password), mwe.setText("🙈" if self.mw_pw.echoMode()==QLineEdit.EchoMode.Normal else "👁")))
        mwc = QPushButton("Connect"); mwc.setStyleSheet("background:#059669;color:white;border:none;border-radius:8px;padding:6px 10px;font-weight:bold;font-size:11px;"); mwc.clicked.connect(self.conn_mini_wifi)
        mwp.addWidget(self.mw_pw, 1); mwp.addWidget(mwe); mwp.addWidget(mwc); mwl.addLayout(mwp)
        mwf = QPushButton("📱 Share QR & Full Wi-Fi Settings"); mwf.setStyleSheet("background:#1e293b;color:#c084fc;border:1px solid #a855f7;border-radius:8px;padding:6px;font-weight:bold;font-size:11px;"); mwf.clicked.connect(lambda: (self.wifi_pop.hide(), subprocess.Popen(f"python3 {UI}/zoco_settings_qt.py Wi-Fi", shell=True)))
        mwl.addWidget(mwf)

        top_f = Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.BypassWindowManagerHint
        for pop in (self.notif_pop, self.cal_pop, self.wg_pop, self.cc, self.ios_lib, self.wifi_pop):
            pop.setParent(None)
            pop.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
            pop.hide()
        self.init_desktop_selection(); self.upd_wx(); QTimer.singleShot(1500, lambda: subprocess.Popen("pkill -x xbindkeys 2>/dev/null; xbindkeys -f $HOME/.xbindkeysrc &", shell=True)); QTimer.singleShot(1200, lambda: subprocess.Popen("xmodmap -e 'clear mod4' -e 'add mod4 = Super_L Super_R' 2>/dev/null; pkill -x xcape 2>/dev/null; xcape -t 350 -e 'Super_L=F12;Super_R=F12' &", shell=True)); t = QTimer(self); t.timeout.connect(self.tick); t.start(1000); self.tick()

    def resizeEvent(self, e):
        w, h = self.width(), self.height()
        self.bg.setGeometry(0, 0, w, h); self.bar.show(); self.bar.raise_(); self.bar.setGeometry(0, 0, w, 36)
        self.bdock.adjustSize(); self.bdock.move((w - self.bdock.width()) // 2, h - self.bdock.height() - 10)
        self.cal_pop.setGeometry((w - 360) // 2, 44, 360, 340)
        self.wg_pop.setGeometry(w - 310, 44, 285, 360)
        self.cc.setGeometry(w - 280, 44, 265, 335)
        self.hud.setGeometry(w - 295, 52, 280, 44)
        self.note.move(w - 295, 112)
        self.lock_ov.setGeometry(0, 0, w, h)
        self.ios_lib.setGeometry(0, 36, 365, h - 36)
        self.ov.setGeometry(0, 36, w, h - 36)

    def load_wp(self):
        wp = os.path.join(HOME, "ZocoOS-Home/Pictures/Wallpapers/Zoco_Emerald.jpg")
        if os.path.exists(os.path.join(UI, "wallpaper.txt")):
            wp = open(os.path.join(UI, "wallpaper.txt")).read().strip().replace("/home/sarvam", HOME)
        if os.path.exists(wp): self.bg.setPixmap(QPixmap(wp))

    def pick_wp(self):
        f, _ = QFileDialog.getOpenFileName(self, "Select Wallpaper", os.path.join(HOME, "ZocoOS-Home/Pictures"), "Images (*.png *.jpg *.jpeg)")
        if f: open(os.path.join(UI, "wallpaper.txt"), "w").write(f); self.bg.setPixmap(QPixmap(f))

    def run_cmd(self, cmd): subprocess.Popen(CMD_MAP.get(cmd, cmd), shell=True)

    def restore_wins(self):
        for line in subprocess.getoutput("wmctrl -l").splitlines():
            wid = line.split()[0]; subprocess.Popen(["wmctrl", "-i", "-a", wid])

    def lock_os(self):
        self.lclk.setText(time.strftime("%I:%M")); self.lock_ov.show(); self.lock_ov.raise_(); self.lpin.setFocus()

    def add_workspace(self, switch_to=True):
        idx = len(self.ws_btns)
        wb = QPushButton(f"WS {idx+1}")
        wb.setStyleSheet("background:#1e2330;color:#94a3b8;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;")
        wb.clicked.connect(lambda _, i=idx: self.switch_ws(i))
        self.ws_box.addWidget(wb); self.ws_btns.append(wb)
        subprocess.Popen(["wmctrl", "-n", str(len(self.ws_btns))])
        if hasattr(self, "wg_ws_box"):
            cb = QCheckBox(f"Show Workspace Tab WS {idx+1}"); cb.setChecked(True)
            cb.toggled.connect(lambda v, i=idx: self.ws_btns[i].setVisible(v))
            self.wg_ws_box.addWidget(cb)
            self.wg_pop.setFixedHeight(min(620, 290 + len(self.ws_btns) * 28))
        if switch_to: self.switch_ws(idx)

    def switch_ws(self, idx):
        subprocess.Popen(["wmctrl", "-n", str(len(self.ws_btns))])
        subprocess.Popen(["wmctrl", "-s", str(idx)])
        for i, b in enumerate(self.ws_btns):
            b.setStyleSheet("background:#38bdf8;color:#090b10;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;" if i == idx else "background:#1e2330;color:#94a3b8;border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;")

    def add_extra_note(self):
        off = len(self.extra_notes) * 28
        n = DragNote(self.cv, [self.width() - 320 - off, 140 + off])
        n.ed.setPlainText("New Note...")
        xb = QPushButton("✕", n)
        xb.setGeometry(n.width() - 32, 6, 24, 24)
        xb.setToolTip("Delete Extra Note")
        xb.setStyleSheet("QPushButton{background:rgba(30,41,59,0.9);color:#cbd5e1;border:1px solid #475569;border-radius:12px;font-weight:bold;font-size:12px;}QPushButton:hover{background:#ef4444;color:#ffffff;border:1px solid #f87171;}")
        xb.clicked.connect(lambda _, note=n: (self.extra_notes.remove(note) if note in self.extra_notes else None, note.deleteLater()))
        xb.show()
        n.show(); n.raise_()
        self.extra_notes.append(n)

    def toggle_zen(self):
        self.zen = not self.zen
        vis = not self.zen
        if self.zen:
            self._zen_saved = [
                (w, w.isVisible()) for w in (
                    getattr(self, "note", None),
                    getattr(self, "bdock", None),
                    getattr(self, "hud", None),
                    getattr(self, "tele_hud", None),
                    getattr(self, "cyber_clk", None),
                    getattr(self, "cmd_bar", None),
                    getattr(self, "net_wx", None),
                    getattr(self, "clip_w", None),
                ) if w is not None
            ] + [(t, t.isVisible()) for t in getattr(self, "tiles", ())] + [(n, n.isVisible()) for n in getattr(self, "extra_notes", ())]
            for w, _ in self._zen_saved:
                w.hide()
            for pop in ("ios_lib", "wg_pop", "cc", "cal_pop", "ov"):
                obj = getattr(self, pop, None)
                if obj is not None: obj.hide()
            self.zen_b.setText("👁 Zen: ON"); self.zen_b.setStyleSheet("background:#581c87;color:#f3e8ff;border:1px solid #c084fc;border-radius:10px;padding:3px 9px;font-size:11px;font-weight:bold;")
        else:
            for w, was_vis in getattr(self, "_zen_saved", ()):
                w.setVisible(was_vis)
            self.zen_b.setText("👁 Zen: OFF"); self.zen_b.setStyleSheet("background:#1a1f2c;color:#c084fc;border:1px solid #a855f7;border-radius:10px;padding:3px 9px;font-size:11px;font-weight:bold;")


    def upd_wx(self):
        def job():
            try:
                city = urllib.request.urlopen("http://ip-api.com", timeout=4).read().decode().strip() or "Chennai"
                temp = urllib.request.urlopen(f"https://wttr.in{city}?format=%c%t", timeout=4).read().decode().strip().replace("+", "")
                if city and temp and "<" not in temp: self.wx = f"{temp} {city}"
            except Exception: pass
        threading.Thread(target=job, daemon=True).start()
        QTimer.singleShot(900000, self.upd_wx)

    def tick(self):
        m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo") if ":" in l} if os.path.exists("/proc/meminfo") else {"MemTotal": 1024, "MemAvailable": 512}
        self.clk.setText(time.strftime("%a %b %d   %I:%M %p"))
        self.ram.setText(f"RAM {(m['MemTotal']-m['MemAvailable'])//1024}/{m['MemTotal']//1024}MB")
        pass
        bat = subprocess.getoutput("cat /sys/class/power_supply/BAT*/capacity 2>/dev/null | head -n1") or "AC"
        usb_name = next((d for r in ("/media/sarvam", "/run/media/sarvam", "/media/user") if os.path.isdir(r) for d in os.listdir(r)), "")
        self.hud_lbl.setText(f"{get_zoco_battery_str()}  •  {self.wx}")

    def contextMenuEvent(self, e):
        m = QMenu(self); m.setStyleSheet("QMenu{background:#151923;color:white;border:1px solid #38bdf8;border-radius:8px;padding:4px;}")
        m.addAction("📄 New Zoco Word Document", lambda: self.run_cmd("open_word"))
        m.addAction("📊 New Zoco Excel Workbook", lambda: self.run_cmd("open_excel"))
        m.addAction("📽 New Zoco PowerPoint Deck", lambda: self.run_cmd("open_ppt"))
        m.addSeparator()
        m.addAction("🖼 Change Desktop Wallpaper...", self.pick_wp)
        m.addAction("🔍 Open Zoco Spotlight (Alt+Space)", lambda: subprocess.Popen(["python3", "/home/sarvam/ZocoOS-UI/zoco_overview.py"]))
        m.addAction("ℹ️ About ZocoOS", lambda: subprocess.Popen(["python3", f"{UI}/zoco_about_qt.py"]))
        m.exec(e.globalPos())

    def save_all(self):
        json.dump(self.apps, open(os.path.join(UI, "apps.json"), "w"), indent=2)
        if hasattr(self, "note"): json.dump({"note_pos": [self.note.x(), self.note.y()]}, open(STATE, "w"))




    def init_desktop_selection(self):
        self._sel_origin=None
        self._rb=SelectionOverlay(self.cv)
        self.bg.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.cv.setMouseTracking(True)
        QApplication.instance().installEventFilter(self)

    def eventFilter(self, obj, ev):
        if obj is not getattr(self, "cv", None) and obj is not getattr(self, "bg", None):
            return super().eventFilter(obj, ev)
        from PyQt6.QtCore import QEvent, QRect
        t=ev.type()
        if t==QEvent.Type.MouseButtonPress and ev.button()==Qt.MouseButton.LeftButton:
            gp=ev.globalPosition().toPoint()
            p=self.cv.mapFromGlobal(gp)
            if self.cv.rect().contains(p):
                child=self.cv.childAt(p)
                if child is None or child is getattr(self, "bg", None):
                    self._sel_origin=p
                    self._rb.setGeometry(self.cv.rect())
                    self._rb.sel_rect=QRect(p, p)
                    self._rb.show(); self._rb.raise_(); self._rb.update()
                    self.cv.grabMouse()
                    for pop in ("ios_lib", "wg_pop", "cc", "cal_pop", "notif_pop"):
                        o=getattr(self, pop, None)
                        if o is not None: o.hide()
                    for tile in self.cv.findChildren(DragTile):
                        col=tile.item.get("color", "#38bdf8")
                        tile.setStyleSheet(f"QToolButton{{background:rgba(24,24,27,0.72);border:1px solid rgba(255,255,255,0.12);border-radius:16px;color:#f8fafc;font-size:11px;font-weight:bold;padding:6px;}}QToolButton:hover{{background:rgba(30,41,59,0.92);border:1px solid {col};}}")
                    return True
        elif t==QEvent.Type.MouseMove and getattr(self, "_sel_origin", None) is not None:
            p=self.cv.mapFromGlobal(ev.globalPosition().toPoint())
            r=QRect(self._sel_origin, p).normalized()
            self._rb.sel_rect=r; self._rb.raise_(); self._rb.update()
            for tile in self.cv.findChildren(DragTile):
                col=tile.item.get("color", "#38bdf8")
                if r.intersects(tile.geometry()):
                    tile.setStyleSheet(f"QToolButton{{background:rgba(37,99,235,0.48);border:2px solid #38bdf8;border-radius:16px;color:#ffffff;font-size:11px;font-weight:bold;padding:6px;}}")
                else:
                    tile.setStyleSheet(f"QToolButton{{background:rgba(24,24,27,0.72);border:1px solid rgba(255,255,255,0.12);border-radius:16px;color:#f8fafc;font-size:11px;font-weight:bold;padding:6px;}}QToolButton:hover{{background:rgba(30,41,59,0.92);border:1px solid {col};}}")
            return True
        elif t==QEvent.Type.MouseButtonRelease and ev.button()==Qt.MouseButton.LeftButton and getattr(self, "_sel_origin", None) is not None:
            self._sel_origin=None
            self.cv.releaseMouse()
            self._rb.sel_rect=None; self._rb.hide()
            return True
        return super().eventFilter(obj, ev)


    def toggle_top_pop(self, target, x, y, w, h, on_open=None):
        for p in (self.notif_pop, self.cal_pop, self.wg_pop, self.cc, self.ios_lib, self.wifi_pop):
            if p is not target and p.isVisible():
                p.hide()
        if target.isVisible():
            target.hide()
            return
        if on_open:
            on_open()
        target.setFixedSize(w, h)
        target.move(x, y)
        target.show(); target.raise_(); target.activateWindow()
        QTimer.singleShot(40, lambda: subprocess.Popen(["wmctrl", "-i", "-r", hex(int(target.winId())), "-b", "add,above"]))

    def scan_mini_wifi(self):
        self.mw_list.clear()
        subprocess.run(["nmcli", "device", "wifi", "rescan"], stderr=subprocess.DEVNULL)
        raw = subprocess.getoutput("nmcli -t -f IN-USE,SSID,SIGNAL,SECURITY dev wifi list 2>/dev/null")
        seen = set()
        for line in raw.splitlines():
            p = line.split(":")
            if len(p) < 4: continue
            in_u, ssid, sig = p[0], p[1].strip(), p[2]
            if not ssid or ssid in seen: continue
            seen.add(ssid)
            it = QListWidgetItem(f"{'[CONNECTED] ' if in_u=='*' else '📶 '}{ssid}  ({sig}%)")
            it.setData(Qt.ItemDataRole.UserRole, ssid)
            self.mw_list.addItem(it)

    def on_mini_wifi_sel(self, it):
        ssid = it.data(Qt.ItemDataRole.UserRole)
        if not ssid: return
        pw = subprocess.getoutput(f"nmcli -s -g 802-11-wireless-security.psk connection show '{ssid}' 2>/dev/null").strip()
        if not pw or "Error:" in pw:
            pw = subprocess.getoutput(f"sudo nmcli -s -g 802-11-wireless-security.psk connection show '{ssid}' 2>/dev/null").strip()
        self.mw_pw.setText("" if "Error:" in pw else pw)
        self.mw_pw.setPlaceholderText(f"Password for {ssid}...")

    def conn_mini_wifi(self):
        it = self.mw_list.currentItem()
        ssid = it.data(Qt.ItemDataRole.UserRole) if it else ""
        if not ssid: return
        pw = self.mw_pw.text().strip()
        subprocess.run(["sudo", "nmcli", "connection", "delete", ssid], stderr=subprocess.DEVNULL)
        cmd = ["sudo", "nmcli", "device", "wifi", "connect", ssid] + (["password", pw] if pw else [])
        if subprocess.run(cmd).returncode == 0:
            subprocess.run(["sudo", "nmcli", "connection", "modify", ssid, "connection.autoconnect", "yes", "802-11-wireless-security.psk-flags", "0"], stderr=subprocess.DEVNULL)
            self.scan_mini_wifi()

    def confirm_power_action(self, title, desc, accent, cmd_fn):
        if getattr(self, "_cfm_box", None):
            self._cfm_box.close()
        box = QFrame(None)
        box.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        box.setFixedSize(360, 195)
        sw, sh = QApplication.primaryScreen().geometry().width(), QApplication.primaryScreen().geometry().height()
        box.move((sw - 360) // 2, (sh - 195) // 2)
        box.setStyleSheet(f"QFrame{{background:rgba(15,23,42,0.98);border:2px solid {accent};border-radius:18px;color:#f8fafc;}}")
        vl = QVBoxLayout(box); vl.setContentsMargins(20, 18, 20, 18); vl.setSpacing(10)
        t = QLabel(title); t.setAlignment(Qt.AlignmentFlag.AlignCenter); t.setStyleSheet(f"color:{accent};font-size:16px;font-weight:bold;border:none;background:transparent;")
        d = QLabel(desc); d.setWordWrap(True); d.setAlignment(Qt.AlignmentFlag.AlignCenter); d.setStyleSheet("color:#cbd5e1;font-size:12px;border:none;background:transparent;")
        row = QHBoxLayout(); row.setSpacing(12)
        no_b = QPushButton("Cancel"); no_b.setStyleSheet("background:#1e293b;color:#cbd5e1;border:1px solid #475569;border-radius:10px;padding:8px 16px;font-weight:bold;")
        no_b.clicked.connect(lambda: (box.hide(), box.deleteLater()))
        yes_b = QPushButton("Confirm"); yes_b.setStyleSheet(f"background:{accent};color:#090b10;border:none;border-radius:10px;padding:8px 18px;font-weight:bold;")
        yes_b.clicked.connect(lambda: (box.hide(), box.deleteLater(), cmd_fn()))
        row.addWidget(no_b); row.addWidget(yes_b)
        vl.addWidget(t); vl.addWidget(d); vl.addLayout(row)
        self._cfm_box = box
        box.show(); box.raise_(); box.activateWindow()
        QTimer.singleShot(40, lambda: subprocess.Popen(["wmctrl", "-i", "-r", hex(int(box.winId())), "-b", "add,above"]))

    def show_power_menu(self):
        if getattr(self, "_pwr_box", None) and self._pwr_box.isVisible():
            self._pwr_box.close(); return
        sw = QApplication.primaryScreen().geometry().width()
        box = QFrame(None)
        box.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        box.setFixedSize(250, 225); box.move(sw - 265, 40)
        box.setStyleSheet("QFrame{background:rgba(15,23,42,0.98);border:1px solid #38bdf8;border-radius:16px;color:#f8fafc;}")
        vl = QVBoxLayout(box); vl.setContentsMargins(14, 12, 14, 12); vl.setSpacing(8)
        hdr = QLabel("⏻  ZocoOS Power & Session"); hdr.setStyleSheet("color:#38bdf8;font-weight:bold;font-size:13px;border:none;background:transparent;"); vl.addWidget(hdr)
        opts = [
            ("🔒  Lock Screen", "#fbbf24", lambda: (box.close(), self.lock_os())),
            ("🔄  Restart System", "#38bdf8", lambda: (box.close(), self.confirm_power_action("🔄 Restart ZocoOS?", "All open windows will close and your laptop will reboot.", "#38bdf8", lambda: subprocess.Popen(["systemctl", "reboot"])))),
            ("⏻  Shut Down", "#f87171", lambda: (box.close(), self.confirm_power_action("⏻ Shut Down ZocoOS?", "All unsaved work will be closed before powering off.", "#f87171", lambda: subprocess.Popen(["systemctl", "poweroff"])))),
            ("👤  Switch User / Sign Out", "#c084fc", lambda: (box.close(), self.confirm_power_action("👤 Switch User / Sign Out?", "Return to the ZocoOS RGB Neural Identity Gateway?", "#c084fc", lambda: subprocess.Popen('sudo sed -i "s|^autologin-user=.*|autologin-user=zoco-gate|; s|^user-session=.*|user-session=zoco-gateway|" /etc/lightdm/lightdm.conf && sudo systemctl restart lightdm', shell=True)))),
        ]
        for lbl, col, fn in opts:
            b = QPushButton(lbl); b.setStyleSheet(f"QPushButton{{background:#1e293b;color:{col};border:1px solid rgba(255,255,255,0.1);border-radius:10px;padding:8px 12px;text-align:left;font-weight:bold;font-size:12px;}}QPushButton:hover{{border:1px solid {col};background:#263348;}}"); b.clicked.connect(fn); vl.addWidget(b)
        self._pwr_box = box
        box.show(); box.raise_(); box.activateWindow()
        QTimer.singleShot(40, lambda: subprocess.Popen(["wmctrl", "-i", "-r", hex(int(box.winId())), "-b", "add,above"]))

if __name__ == "__main__":
    app = QApplication(sys.argv); w = ZocoDesktop(); w.setGeometry(app.primaryScreen().geometry()); w.showNormal(); sys.exit(app.exec())
