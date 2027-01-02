import sys, os, platform, subprocess
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QListWidget, QListWidgetItem, QLineEdit,
                             QMessageBox, QTabWidget, QSlider, QFileDialog)
from PyQt6.QtCore import Qt

class ZocoSettingsHub(QWidget):
    def __init__(self, tab="Wi-Fi"):
        super().__init__()
        self.setWindowTitle("ZocoOS Settings — System & Connectivity Control")
        self.resize(760, 560)
        self.setStyleSheet("""
            QWidget { background: #070b14; color: #f8fafc; font-family: Sans; }
            QTabWidget::pane { background: rgba(15, 23, 42, 0.94); border: 1px solid #38bdf8; border-radius: 16px; padding: 10px; }
            QTabBar::tab { background: #1e293b; color: #94a3b8; padding: 10px 18px; border-top-left-radius: 12px; border-top-right-radius: 12px; font-weight: bold; margin-right: 4px; }
            QTabBar::tab:selected { background: #2563eb; color: white; }
            QPushButton { background: #1e293b; color: #38bdf8; border: 1px solid #334155; border-radius: 10px; padding: 8px 14px; font-weight: bold; }
            QPushButton:hover { background: #2563eb; color: white; border: 1px solid #38bdf8; }
            QListWidget { background: #0f172a; border: 1px solid #1e293b; border-radius: 12px; padding: 6px; font-size: 13px; }
            QListWidget::item { padding: 11px; border-radius: 8px; border-bottom: 1px solid #1e293b; }
            QListWidget::item:selected { background: rgba(56, 189, 248, 0.25); color: #38bdf8; }
            QLineEdit { background: #0f172a; color: white; border: 1px solid #38bdf8; border-radius: 10px; padding: 9px 12px; font-size: 13px; }
        """)
        root = QVBoxLayout(self); root.setContentsMargins(18, 16, 18, 16); root.setSpacing(10)

        hdr = QHBoxLayout()
        title = QLabel("◈  ZOCO OS 1.0   //   SYSTEM SETTINGS & CONTROL HUB")
        title.setStyleSheet("color:#38bdf8;font-size:14px;font-weight:bold;letter-spacing:1.5px;")
        self.stat = QLabel("System Ready")
        self.stat.setStyleSheet("color:#34d399;font-size:12px;font-weight:bold;")
        hdr.addWidget(title); hdr.addStretch(); hdr.addWidget(self.stat)
        root.addLayout(hdr)

        self.tabs = QTabWidget()

        # Tab 1: Wi-Fi
        w_pg = QWidget(); wl = QVBoxLayout(w_pg); wl.setSpacing(10)
        wbar = QHBoxLayout()
        for lbl, fn in (("🔄 Scan Wi-Fi", self.scan_wifi), ("📶 Enable Radio", lambda: self.wifi_radio("on")), ("✖ Disconnect", self.disc_wifi)):
            b = QPushButton(lbl); b.clicked.connect(fn); wbar.addWidget(b)
        wbar.addStretch(); wl.addLayout(wbar)
        self.wlist = QListWidget(); self.wlist.itemClicked.connect(self.on_wifi_sel)
        wl.addWidget(self.wlist, 1)
        crow = QHBoxLayout()
        self.pw_in = QLineEdit(); self.pw_in.setEchoMode(QLineEdit.EchoMode.Password)
        self.pw_in.setPlaceholderText("Select a Wi-Fi network above & enter password...")
        self.pw_in.returnPressed.connect(self.conn_wifi)
        cb = QPushButton("⚡ Connect"); cb.setStyleSheet("background:#059669;color:white;border:none;padding:9px 18px;")
        cb.clicked.connect(self.conn_wifi)
        crow.addWidget(self.pw_in, 1); crow.addWidget(cb); wl.addLayout(crow)
        self.tabs.addTab(w_pg, "📶 Wi-Fi")

        # Tab 2: Bluetooth
        b_pg = QWidget(); bl = QVBoxLayout(b_pg); bl.setSpacing(10)
        bbar = QHBoxLayout()
        for lbl, fn in (("🔍 Scan (8s)", self.scan_bt), ("ᛒ Power ON", lambda: self.bt_power(True)), ("🔗 Pair & Connect", self.pair_bt), ("✖ Disconnect", self.disc_bt)):
            b = QPushButton(lbl); b.clicked.connect(fn); bbar.addWidget(b)
        bbar.addStretch(); bl.addLayout(bbar)
        self.blist = QListWidget(); bl.addWidget(self.blist, 1)
        self.tabs.addTab(b_pg, "ᛒ Bluetooth")

        # Tab 3: Display & Brightness
        d_pg = QWidget(); dl = QVBoxLayout(d_pg); dl.setSpacing(14)
        dl.addWidget(QLabel("🖥 Screen Brightness & Resolution Control"))
        self.br_lbl = QLabel("Brightness: 90%"); dl.addWidget(self.br_lbl)
        br_sl = QSlider(Qt.Orientation.Horizontal); br_sl.setRange(25, 100); br_sl.setValue(90)
        br_sl.valueChanged.connect(self.set_brightness); dl.addWidget(br_sl)
        res_row = QHBoxLayout()
        for res in ("1920x1080", "1600x900", "1366x768", "1280x720"):
            rb = QPushButton(res)
            rb.clicked.connect(lambda _, r=res: subprocess.Popen(f"xrandr -s {r}", shell=True))
            res_row.addWidget(rb)
        dl.addLayout(res_row); dl.addStretch()
        self.tabs.addTab(d_pg, "🖥 Display")

        # Tab 4: Personalization & Lock Screen
        p_pg = QWidget(); pl = QVBoxLayout(p_pg); pl.setSpacing(12)
        pl.addWidget(QLabel("🎨 Desktop Wallpaper, Lock Gateway & Workspace Controls"))
        wp_b = QPushButton("🖼 Choose Desktop Wallpaper..."); wp_b.clicked.connect(self.pick_desk_wp)
        gw_b = QPushButton("🔒 Open Neural Identity Gateway (Lock / Users)"); gw_b.clicked.connect(lambda: subprocess.Popen(["python3", os.path.expanduser("~/ZocoOS-UI/zoco_greeter.py")]))
        rl_b = QPushButton("🔄 Reload ZocoOS Desktop Shell"); rl_b.clicked.connect(lambda: subprocess.Popen("pkill -f zoco_qt_desktop.py && nohup python3 ~/ZocoOS-UI/zoco_qt_desktop.py >/dev/null 2>&1 &", shell=True))
        for b in (wp_b, gw_b, rl_b): pl.addWidget(b)
        pl.addStretch()
        self.tabs.addTab(p_pg, "🎨 Personalize")

        # Tab 5: About This PC (Live Hardware & OS Specifications)
        a_pg = QWidget(); al = QVBoxLayout(a_pg); al.setSpacing(10)
        hero = QLabel("⚡  ZocoOS GNU/Linux 1.0  —  About This PC")
        hero.setStyleSheet("color:#38bdf8;font-size:16px;font-weight:bold;padding:4px 0;")
        al.addWidget(hero)

        cpu_m = "Unknown Processor"
        if os.path.exists("/proc/cpuinfo"):
            for ln in open("/proc/cpuinfo"):
                if "model name" in ln:
                    cpu_m = ln.split(":", 1).pop().strip(); break

        ram_gb = "32 GB"
        if os.path.exists("/proc/meminfo"):
            for ln in open("/proc/meminfo"):
                if ln.startswith("MemTotal:"):
                    kb = int(ln.split().pop(1))
                    ram_gb = f"{kb / (1024*1024):.1f} GB ({kb // 1024} MB)"; break

        gpu_m = subprocess.getoutput("lspci 2>/dev/null | grep -iE 'vga|3d|display' | cut -d: -f3 | head -n1").strip() or "Integrated Graphics"
        st_v = os.statvfs("/")
        tot_gb = (st_v.f_blocks * st_v.f_frsize) / (1024**3)
        free_gb = (st_v.f_bavail * st_v.f_frsize) / (1024**3)
        host_n = subprocess.getoutput("hostname").strip() or "zocoos"

        specs = [
            ("Operating System", "ZocoOS GNU/Linux 1.0 (Neural Desktop Edition)"),
            ("Architect & Founder", "Sarvesh Mahadevan (@sarvam)"),
            ("Device Hostname", host_n),
            ("Processor (CPU)", cpu_m),
            ("Graphics (GPU)", gpu_m),
            ("Installed Memory (RAM)", ram_gb),
            ("System Storage (/)", f"{tot_gb - free_gb:.1f} GB used of {tot_gb:.1f} GB ({free_gb:.1f} GB free)"),
            ("Linux Kernel", f"{platform.release()} ({platform.machine()})"),
            ("Protected Core Suite", "Zoco Word, Excel, PowerPoint, Teams, Mail, ZocoOS AI"),
        ]
        for k, v in specs:
            row = QLabel(f"<b style='color:#38bdf8;'>{k}:</b>  <span style='color:#f8fafc;'>{v}</span>")
            row.setStyleSheet("background:#0f172a;border:1px solid #1e293b;border-radius:8px;padding:7px 12px;font-size:12px;")
            al.addWidget(row)
        al.addStretch()
        gh_btn = QPushButton("🚀 Sync ZocoOS 1.0 to GitHub"); gh_btn.setStyleSheet("background:#1e293b;color:#34d399;border:1px solid #10b981;border-radius:10px;padding:9px 14px;font-weight:bold;"); gh_btn.clicked.connect(lambda: (self.stat.setText("Syncing..."), QApplication.processEvents(), ok:=sync_zocoos_github(), self.stat.setText("✔ GitHub Synced" if ok[0] else "⚠ Sync Failed"), QMessageBox.information(self, "GitHub Sync", ok[1] or "Synced!"))); al.addWidget(gh_btn)
        self.tabs.addTab(a_pg, "💻 About PC")

        root.addWidget(self.tabs, 1)
        tmap = {"wifi": 0, "bt": 1, "blue": 1, "disp": 2, "pers": 3, "about": 4}
        for k, idx in tmap.items():
            if k in tab.lower(): self.tabs.setCurrentIndex(idx); break
        self.scan_wifi(); self.list_bt()

    def set_brightness(self, v):
        self.br_lbl.setText(f"Brightness: {v}%")
        out = subprocess.getoutput("xrandr --query | grep ' connected' | cut -d' ' -f1 | head -n1").strip()
        if out: subprocess.Popen(["xrandr", "--output", out, "--brightness", f"{v/100:.2f}"])

    def pick_desk_wp(self):
        wp_dir = os.path.expanduser("~/ZocoOS-Home/Pictures/Wallpapers")
        f, _ = QFileDialog.getOpenFileName(self, "Choose Wallpaper", wp_dir, "Images (*.png *.jpg *.jpeg *.webp)")
        if f:
            open(os.path.expanduser("~/ZocoOS-UI/wallpaper.txt"), "w").write(f)
            subprocess.Popen("pkill -f zoco_qt_desktop.py && nohup python3 ~/ZocoOS-UI/zoco_qt_desktop.py >/dev/null 2>&1 &", shell=True)

    def wifi_radio(self, state):
        subprocess.run(["sudo", "rfkill", "unblock", "wifi"], stderr=subprocess.DEVNULL)
        subprocess.run(["nmcli", "radio", "wifi", state], stderr=subprocess.DEVNULL)
        self.scan_wifi()

    def scan_wifi(self):
        self.wlist.clear()
        subprocess.run(["sudo", "rfkill", "unblock", "wifi"], stderr=subprocess.DEVNULL)
        subprocess.run(["nmcli", "radio", "wifi", "on"], stderr=subprocess.DEVNULL)
        subprocess.run(["nmcli", "device", "wifi", "rescan"], stderr=subprocess.DEVNULL)
        act = subprocess.getoutput("nmcli -t -f ACTIVE,SSID dev wifi 2>/dev/null | grep '^yes' | cut -d: -f2").strip()
        self.stat.setText(f"● Wi-Fi: {act}" if act else "○ Wi-Fi Disconnected")
        raw = subprocess.getoutput("nmcli -t -f IN-USE,SSID,SIGNAL,SECURITY dev wifi list 2>/dev/null")
        seen = set()
        for line in raw.splitlines():
            p = line.split(":")
            if len(p) < 4: continue
            in_u = p.pop(0); ssid = p.pop(0).strip(); sig = p.pop(0); sec = p.pop(0)
            if not ssid or ssid in seen: continue
            seen.add(ssid)
            val = int(sig) if sig.isdigit() else 50
            bars = "▂▄▆█" if val > 70 else ("▂▄▆_" if val > 40 else "▂▄__")
            mark = "✔ CONNECTED  •  " if in_u == "*" else ""
            it = QListWidgetItem(f"{mark}📶 {ssid}    [{bars} {val}%]    🔒 {sec or 'Open'}")
            it.setData(Qt.ItemDataRole.UserRole, ssid)
            self.wlist.addItem(it)
        if self.wlist.count() == 0:
            self.wlist.addItem("No Wi-Fi networks found — click Enable Radio then Scan Wi-Fi")

    def on_wifi_sel(self, it):
        ssid = it.data(Qt.ItemDataRole.UserRole)
        if ssid:
            self.pw_in.setPlaceholderText(f"Enter password for '{ssid}'...")
            self.pw_in.setFocus()

    def conn_wifi(self):
        it = self.wlist.currentItem()
        ssid = it.data(Qt.ItemDataRole.UserRole) if it else None
        if not ssid:
            QMessageBox.information(self, "Select Network", "Click a Wi-Fi network first."); return
        pw = self.pw_in.text().strip()
        self.stat.setText(f"Connecting to {ssid}...")
        QApplication.processEvents()
        subprocess.run(["nmcli", "connection", "delete", ssid], stderr=subprocess.DEVNULL)
        cmd = ["nmcli", "device", "wifi", "connect", ssid]
        if pw: cmd.extend(["password", pw])
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0:
            self.pw_in.clear(); self.scan_wifi()
            QMessageBox.information(self, "Wi-Fi Connected", f"Connected to {ssid}!")
        else:
            self.stat.setText("Wrong Wi-Fi Password")
            QMessageBox.critical(self, "Wi-Fi Error", f"Could not connect to {ssid}.\nCheck password.\n{res.stderr or res.stdout}")

    def disc_wifi(self):
        dev = subprocess.getoutput("nmcli -t -f DEVICE,TYPE dev 2>/dev/null | grep ':wifi$' | cut -d: -f1 | head -n1").strip()
        if dev: subprocess.run(["nmcli", "device", "disconnect", dev])
        self.scan_wifi()

    def bt_power(self, on=True):
        subprocess.run(["sudo", "rfkill", "unblock", "bluetooth"], stderr=subprocess.DEVNULL)
        subprocess.run(["sudo", "systemctl", "start", "bluetooth"], stderr=subprocess.DEVNULL)
        subprocess.run(["bluetoothctl", "power", "on" if on else "off"], stderr=subprocess.DEVNULL)
        self.list_bt()

    def list_bt(self):
        self.blist.clear()
        raw = subprocess.getoutput("bluetoothctl devices 2>/dev/null")
        for line in raw.splitlines():
            parts = line.split(" ", 2)
            if len(parts) >= 3 and parts.pop(0) == "Device":
                mac = parts.pop(0); name = parts.pop(0)
                info = subprocess.getoutput(f"bluetoothctl info {mac} 2>/dev/null")
                conn = "✔ CONNECTED  •  " if "Connected: yes" in info else ("🔗 Paired  •  " if "Paired: yes" in info else "")
                it = QListWidgetItem(f"{conn}ᛒ {name}   [{mac}]")
                it.setData(Qt.ItemDataRole.UserRole, mac)
                self.blist.addItem(it)
        if self.blist.count() == 0:
            self.blist.addItem("No Bluetooth devices listed — click Power ON then Scan (8s)")

    def scan_bt(self):
        self.bt_power(True); self.stat.setText("Scanning Bluetooth (8s)...")
        QApplication.processEvents()
        subprocess.run(["bluetoothctl", "--timeout", "8", "scan", "on"], stderr=subprocess.DEVNULL)
        self.list_bt(); self.stat.setText("Bluetooth Scan Complete")

    def pair_bt(self):
        it = self.blist.currentItem()
        mac = it.data(Qt.ItemDataRole.UserRole) if it else None
        if not mac:
            QMessageBox.information(self, "Select Device", "Click a Bluetooth device first."); return
        subprocess.run(["bluetoothctl", "pair", mac], stderr=subprocess.DEVNULL)
        subprocess.run(["bluetoothctl", "trust", mac], stderr=subprocess.DEVNULL)
        res = subprocess.run(["bluetoothctl", "connect", mac], capture_output=True, text=True)
        self.list_bt()
        if res.returncode == 0 or "Connection successful" in res.stdout:
            QMessageBox.information(self, "Bluetooth Connected", f"Connected to {mac}!")
        else:
            QMessageBox.warning(self, "Bluetooth Error", f"Could not connect to {mac}.")

    def disc_bt(self):
        it = self.blist.currentItem()
        mac = it.data(Qt.ItemDataRole.UserRole) if it else None
        if mac: subprocess.run(["bluetoothctl", "disconnect", mac], stderr=subprocess.DEVNULL)
        self.list_bt()


def sync_zocoos_github(commit_msg="Sync ZocoOS 1.0 update"):
    import shutil, glob
    sd=os.path.expanduser("~/ZocoOS-1.0-Sync")
    u,r="Sarvesh-zoco","ZocoOS-1.0"
    if not os.path.isdir(os.path.join(sd,".git")): subprocess.run(["git","clone",f"https://github.com{u}/{r}.git",sd])
    subprocess.run(["git","-C",sd,"pull","--rebase","origin","main"])
    ud=os.path.join(sd,"ZocoOS-UI"); os.makedirs(ud,exist_ok=True)
    [shutil.copy2(f,ud) for f in glob.glob(os.path.expanduser("~/ZocoOS-UI/*.py"))]
    af=os.path.expanduser("~/ZocoOS-UI/apps.json")
    if os.path.exists(af): shutil.copy2(af,ud)
    idst=os.path.join(ud,"icons"); os.makedirs(idst,exist_ok=True)
    [shutil.copy2(i,idst) for i in glob.glob(os.path.expanduser("~/ZocoOS-UI/icons/*")) if os.path.isfile(i)]
    [os.remove(x) for p in ("*.bak*","ai_key.txt","notes.txt","clipboard_history.json","desktop_state.json","notif_settings.json") for x in glob.glob(os.path.join(ud,p))]
    subprocess.run(["git","-C",sd,"add","-A"])
    if subprocess.run(["git","-C",sd,"diff","--cached","--quiet"]).returncode!=0:
        subprocess.run(["git","-C",sd,"commit","-m",commit_msg])
        r2=subprocess.run(["git","-C",sd,"push","origin","main"],capture_output=True,text=True)
        return r2.returncode==0, (r2.stdout or r2.stderr).strip()
    return True, "Already up to date"

if __name__ == "__main__":
    app = QApplication(sys.argv)
    arg_tab = sys.argv.pop() if len(sys.argv) > 1 else "Wi-Fi"
    w = ZocoSettingsHub(arg_tab); w.show(); sys.exit(app.exec())
