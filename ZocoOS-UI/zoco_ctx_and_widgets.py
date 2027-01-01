import os, time, shutil, subprocess
from PyQt6.QtWidgets import (QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QMenu, QFileDialog, QInputDialog, QApplication, QTextEdit)
from PyQt6.QtCore import Qt, QTimer

class NetWeatherWidget(QFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.setFixedSize(275, 102)
        self.setStyleSheet("QFrame{background:rgba(10,15,28,0.82);border:1px solid #34d399;border-radius:16px;}QLabel{color:#e2e8f0;font-size:11px;font-weight:bold;border:none;background:transparent;}")
        l = QVBoxLayout(self); l.setContentsMargins(12, 8, 12, 8); l.setSpacing(4)
        hdr = QLabel("🌐 NETWORK & CHENNAI WEATHER"); hdr.setStyleSheet("color:#34d399;font-size:11px;font-weight:bold;")
        self.wifi_lbl = QLabel("Wi-Fi: Scanning...")
        self.ip_lbl = QLabel("IP: 127.0.0.1")
        self.wx_lbl = QLabel("Chennai: 30°C  •  Clear Sky")
        for w in (hdr, self.wifi_lbl, self.ip_lbl, self.wx_lbl): l.addWidget(w)
        tm = QTimer(self); tm.timeout.connect(self.upd); tm.start(5000); self.upd()

    def upd(self):
        ssid = subprocess.getoutput("nmcli -t -f ACTIVE,SSID dev wifi 2>/dev/null | grep '^yes' | cut -d: -f2").strip()
        ip = subprocess.getoutput("hostname -I 2>/dev/null").strip().split().pop(0) if subprocess.getoutput("hostname -I 2>/dev/null").strip() else "Offline"
        self.wifi_lbl.setText(f"Wi-Fi: {ssid or 'Disconnected'}")
        self.ip_lbl.setText(f"Local IP: {ip}")

class ClipVaultWidget(QFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.setFixedSize(275, 118)
        self.setStyleSheet("QFrame{background:rgba(10,15,28,0.82);border:1px solid #f59e0b;border-radius:16px;}QLabel{color:#fbbf24;font-size:11px;font-weight:bold;border:none;background:transparent;}QTextEdit{background:rgba(15,23,42,0.9);color:#f8fafc;border:1px solid #334155;border-radius:8px;font-size:11px;padding:4px;}QPushButton{background:#1e293b;color:#fbbf24;border:1px solid #f59e0b;border-radius:6px;padding:3px 8px;font-size:10px;font-weight:bold;}")
        l = QVBoxLayout(self); l.setContentsMargins(10, 8, 10, 8); l.setSpacing(5)
        top = QHBoxLayout()
        hdr = QLabel("📋 QUICK CLIPBOARD"); top.addWidget(hdr); top.addStretch()
        cp_b = QPushButton("Copy"); cp_b.clicked.connect(lambda: QApplication.clipboard().setText(self.box.toPlainText()))
        gr_b = QPushButton("Paste"); gr_b.clicked.connect(lambda: self.box.setPlainText(QApplication.clipboard().text()))
        top.addWidget(gr_b); top.addWidget(cp_b); l.addLayout(top)
        self.box = QTextEdit(); self.box.setPlaceholderText("Quick scratchpad & clipboard...")
        l.addWidget(self.box)

def paste_to_desktop(desk):
    d_path = os.path.expanduser("~/ZocoOS-Home/Desktop")
    os.makedirs(d_path, exist_ok=True)
    md = QApplication.clipboard().mimeData()
    if md and md.hasUrls():
        for u in md.urls():
            src = u.toLocalFile()
            if src and os.path.exists(src):
                dst = os.path.join(d_path, os.path.basename(src))
                if os.path.isdir(src): shutil.copytree(src, dst, dirs_exist_ok=True)
                else: shutil.copy2(src, dst)

def show_upgraded_desktop_menu(desk, gpos):
    m = QMenu(desk)
    m.setStyleSheet("""
        QMenu { background: #242424; color: #f2f2f2; border: 1px solid #3c3c3c; border-radius: 10px; padding: 6px 0px; font-family: Sans; font-size: 13px; }
        QMenu::item { padding: 8px 26px 8px 18px; }
        QMenu::item:selected { background: #383838; color: #ffffff; }
        QMenu::item:disabled { color: #757575; }
        QMenu::separator { height: 1px; background: #383838; margin: 4px 0px; }
    """)

    m.addAction("New Folder", lambda: create_desktop_item(desk, True))
    m.addSeparator()

    act_paste = m.addAction("Paste", lambda: paste_to_desktop(desk))
    md = QApplication.clipboard().mimeData()
    act_paste.setEnabled(bool(md and md.hasUrls()))

    m.addAction("Select All", lambda: [t.setStyleSheet("background:rgba(56,189,248,0.28);border:1px solid #38bdf8;border-radius:14px;") for t in getattr(desk, "tiles", list())])
    m.addSeparator()

    m.addAction("Arrange Icons", lambda: [t.move(28 + (i // 6) * 105, 56 + (i % 6) * 105) for i, t in enumerate(getattr(desk, "tiles", list()))])

    sub = m.addMenu("Arrange By...")
    sub.setStyleSheet(m.styleSheet())
    sub.addAction("Name", lambda: [t.move(28 + (i // 6) * 105, 56 + (i % 6) * 105) for i, t in enumerate(sorted(getattr(desk, "tiles", list()), key=lambda x: x.app.get("name", "")))])
    sub.addAction("Type", lambda: [t.move(28 + (i // 6) * 105, 56 + (i % 6) * 105) for i, t in enumerate(sorted(getattr(desk, "tiles", list()), key=lambda x: x.app.get("cmd", "")))])
    m.addSeparator()

    d_dir = os.path.expanduser("~/ZocoOS-Home/Desktop")
    os.makedirs(d_dir, exist_ok=True)
    m.addAction("Show Desktop in Files", lambda: subprocess.Popen(["python3", os.path.expanduser("~/ZocoOS-UI/zoco_apps_qt.py"), "files", d_dir]))
    m.addAction("Open in Terminal", lambda: subprocess.Popen(["/usr/local/bin/zoco-terminal", f"--working-directory={d_dir}"]))
    m.addSeparator()

    m.addAction("Change Background...", lambda: pick_wallpaper(desk))
    m.addAction("Desktop Icons Settings", lambda: (desk.wg_pop.setVisible(True), desk.wg_pop.raise_()))
    m.addAction("Display Settings", lambda: subprocess.Popen(["python3", os.path.expanduser("~/ZocoOS-UI/zoco_settings_qt.py"), "Display"]))
    m.exec(gpos)


def create_desktop_item(desk, is_dir):
    d_path = os.path.expanduser("~/ZocoOS-Home/Desktop")
    os.makedirs(d_path, exist_ok=True)
    title = "New Folder" if is_dir else "New File"
    prompt = "Folder name:" if is_dir else "File name (e.g. ideas.txt):"
    nm, ok = QInputDialog.getText(desk, title, prompt)
    if ok and nm.strip():
        target = os.path.join(d_path, nm.strip())
        if is_dir: os.makedirs(target, exist_ok=True)
        else: open(target, "w").close()

def pick_wallpaper(desk):
    wp_dir = os.path.expanduser("~/ZocoOS-Home/Pictures/Wallpapers")
    f, _ = QFileDialog.getOpenFileName(desk, "Choose Desktop Wallpaper", wp_dir, "Images (*.png *.jpg *.jpeg *.webp)")
    if f:
        open(os.path.expanduser("~/ZocoOS-UI/wallpaper.txt"), "w").write(f)
        desk.set_wp(f)

def cycle_wallpaper(desk):
    wp_dir = os.path.expanduser("~/ZocoOS-Home/Pictures/Wallpapers")
    if not os.path.isdir(wp_dir): return
    files = sorted([os.path.join(wp_dir, x) for x in os.listdir(wp_dir) if x.lower().endswith((".png", ".jpg", ".jpeg"))])
    if not files: return
    wf = os.path.expanduser("~/ZocoOS-UI/wallpaper.txt")
    cur = open(wf).read().strip() if os.path.isfile(wf) else ""
    nxt = files[(files.index(cur) + 1) % len(files)] if cur in files else files.copy().pop(0)
    open(wf, "w").write(nxt)
    desk.set_wp(nxt)
