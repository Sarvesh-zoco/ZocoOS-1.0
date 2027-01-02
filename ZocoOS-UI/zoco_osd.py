import sys, os, subprocess
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import QApplication, QWidget, QHBoxLayout, QLabel, QProgressBar
from PyQt6.QtCore import Qt, QTimer

def run_action(act):
    if act == "vol_up":
        subprocess.run(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "0"])
        subprocess.run(["wpctl", "set-volume", "-l", "1.5", "@DEFAULT_AUDIO_SINK@", "5%+"])
    elif act == "vol_down":
        subprocess.run(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", "5%-"])
    elif act == "vol_mute":
        subprocess.run(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "toggle"])
    elif act == "mic_mute":
        subprocess.run(["wpctl", "set-mute", "@DEFAULT_AUDIO_SOURCE@", "toggle"])
    elif act == "bri_up":
        subprocess.run(["sudo", "brightnessctl", "set", "+5%"])
    elif act == "bri_down":
        subprocess.run(["sudo", "brightnessctl", "set", "5%-"])
    elif act == "airplane":
        st = subprocess.getoutput("nmcli radio all").splitlines()
        is_on = any("enabled" in l for l in st[1:])
        subprocess.run(["nmcli", "radio", "all", "off" if is_on else "on"])
        return ("✈️" if is_on else "📶", "Airplane ON" if is_on else "Wireless ON", 0 if is_on else 100, "#f59e0b" if is_on else "#34d399")
    elif act == "display":
        subprocess.run(["xrandr", "--auto"])
        subprocess.Popen(["python3", os.path.expanduser("~/ZocoOS-UI/zoco_settings_qt.py"), "Display"])
        return ("🖥️", "Display Synced", 100, "#38bdf8")
    elif act == "bluetooth":
        subprocess.Popen(["python3", os.path.expanduser("~/ZocoOS-UI/zoco_settings_qt.py"), "Bluetooth"])
        return ("ᛒ", "Bluetooth", 100, "#60a5fa")
    elif act == "settings":
        subprocess.Popen(["python3", os.path.expanduser("~/ZocoOS-UI/zoco_settings_qt.py")])
        return ("⚙️", "Zoco Settings", 100, "#c084fc")

    if act in ("vol_up", "vol_down", "vol_mute"):
        out = subprocess.getoutput("wpctl get-volume @DEFAULT_AUDIO_SINK@")
        muted = "[MUTED]" in out
        val = int(round(float(out.split()[1]) * 100)) if len(out.split()) > 1 else 0
        return ("🔇" if muted or val == 0 else "🔊", f"Muted ({val}%)" if muted else f"{val}%", min(100, val), "#f87171" if muted else "#38bdf8")
    elif act == "mic_mute":
        out = subprocess.getoutput("wpctl get-volume @DEFAULT_AUDIO_SOURCE@")
        muted = "[MUTED]" in out
        return ("🎙️", "Mic Muted" if muted else "Mic Active", 0 if muted else 100, "#f87171" if muted else "#c084fc")
    else:
        cur = int(subprocess.getoutput("sudo brightnessctl get").strip() or 0)
        mx = int(subprocess.getoutput("sudo brightnessctl max").strip() or 100)
        pct = max(1, min(100, int(round((cur / max(1, mx)) * 100))))
        return ("☀️", f"{pct}%", pct, "#34d399")

if __name__ == "__main__":
    act = sys.argv[1] if len(sys.argv) > 1 else "vol_up"
    icon, txt, pct, col = run_action(act)
    app = QApplication(sys.argv)
    w = QWidget()
    w.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.BypassWindowManagerHint | Qt.WindowType.Tool)
    w.setFixedSize(310, 52)
    sw, sh = app.primaryScreen().geometry().width(), app.primaryScreen().geometry().height()
    w.move((sw - 310) // 2, sh - 115)
    w.setStyleSheet(f"QWidget{{background:rgba(15,23,42,0.96);border:1.5px solid {col};border-radius:16px;color:#f8fafc;}}")
    lay = QHBoxLayout(w); lay.setContentsMargins(14, 8, 14, 8); lay.setSpacing(10)
    ic_l = QLabel(icon); ic_l.setStyleSheet("font-size:18px;border:none;background:transparent;")
    bar = QProgressBar(); bar.setRange(0, 100); bar.setValue(pct); bar.setTextVisible(False); bar.setFixedHeight(8)
    bar.setStyleSheet(f"QProgressBar{{background:#1e293b;border:none;border-radius:4px;}}QProgressBar::chunk{{background:{col};border-radius:4px;}}")
    tx_l = QLabel(txt); tx_l.setStyleSheet(f"color:{col};font-weight:bold;font-size:12px;border:none;background:transparent;min-width:85px;")
    tx_l.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    lay.addWidget(ic_l); lay.addWidget(bar, 1); lay.addWidget(tx_l)
    w.show(); w.raise_()
    QTimer.singleShot(1350, app.quit)
    sys.exit(app.exec())
