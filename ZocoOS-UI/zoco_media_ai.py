from zoco_ai_panel import ask_general_ai
from zoco_ai_panel import ask_general_ai
from zoco_win_kit import wrap_zoco_window
import sys, os, subprocess
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QTextEdit, QLineEdit, QPushButton, QListWidget, QFileDialog)
from PyQt6.QtCore import Qt

BASE, HOME = os.path.expanduser("~/ZocoOS-UI"), os.path.expanduser("~/ZocoOS-Home")
QSS = """
QWidget { background: #0d0f14; color: #f8fafc; font-family: Sans; }
QTextEdit, QListWidget { background: #141821; border: 1px solid #262d3d; border-radius: 14px; padding: 10px; font-size: 13px; }
QLineEdit { background: #1a1f2c; border: 1px solid #38bdf8; border-radius: 12px; padding: 8px 12px; font-size: 13px; }
QPushButton { background: #2563eb; color: white; border-radius: 10px; padding: 7px 14px; font-weight: bold; }
"""

class ZocoAI(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowTitle("ZocoOS AI"); self.resize(680, 520); self.setStyleSheet(QSS); self.last_code = ""; self.hist = []; self.hist = []
        lay = QVBoxLayout(self); hdr = QLabel("🧠  ZocoOS AI  •  System & Code Assistant"); hdr.setStyleSheet("font-size:16px;font-weight:bold;color:#38bdf8;"); lay.addWidget(hdr)
        self.chat = QTextEdit(); self.chat.setReadOnly(True); self.chat.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse | Qt.TextInteractionFlag.TextSelectableByKeyboard); self.chat.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse | Qt.TextInteractionFlag.TextSelectableByKeyboard); self.chat.setPlainText("Hi Sarvam! 👋 I'm ZocoOS AI. Talk to me naturally—ask any question, say 'open word', check your battery & RAM, or ask me to write Python code!"); lay.addWidget(self.chat)
        row = QHBoxLayout(); self.inp = QLineEdit(); self.inp.setPlaceholderText("Ask Zoco AI or type: code fibonacci..."); self.inp.returnPressed.connect(self.ask)
        send_b = QPushButton("Send"); send_b.clicked.connect(self.ask); key_b = QPushButton("⚙ API Key"); key_b.clicked.connect(lambda: open(os.path.expanduser("~/ZocoOS-UI/ai_key.txt"),"w").write(__import__("PyQt6.QtWidgets").QInputDialog.getText(self,"ZocoOS AI","Paste Gemini API Key:")[0].strip())); row.addWidget(key_b)
        cp_b = QPushButton("📋 Copy Reply"); cp_b.clicked.connect(lambda: QApplication.clipboard().setText(self.chat.textCursor().selectedText() or self.hist[-1].split("ZocoOS AI: ")[-1] if self.hist else "")); row.addWidget(cp_b)
        key_b = QPushButton("⚙ API Key"); key_b.clicked.connect(lambda: open(os.path.expanduser("~/ZocoOS-UI/ai_key.txt"),"w").write(__import__("PyQt6.QtWidgets").QInputDialog.getText(self,"ZocoOS AI","Paste Gemini API Key:")[0].strip())); row.addWidget(key_b)
        cp_b = QPushButton("📋 Copy Reply"); cp_b.clicked.connect(lambda: QApplication.clipboard().setText(self.chat.textCursor().selectedText() or self.hist[-1].split("ZocoOS AI: ")[-1] if self.hist else "")); row.addWidget(cp_b)
        code_b = QPushButton("Send to Code Studio"); code_b.setStyleSheet("background:#059669;"); code_b.clicked.connect(self.to_studio)
        row.addWidget(self.inp); row.addWidget(send_b); row.addWidget(code_b); lay.addLayout(row)
    def ask(self):
        q = self.inp.text().strip(); ql = q.lower(); self.inp.clear()
        if not q: return
        self.chat.append(f"\nYou: {q}"); QApplication.processEvents()
        apps = {"chrome": "google-chrome", "word": "python3 ~/ZocoOS-UI/zoco_word_pro.py", "excel": "python3 ~/ZocoOS-UI/zoco_excel_pro.py", "powerpoint": "python3 ~/ZocoOS-UI/zoco_ppt_pro.py", "files": "python3 ~/ZocoOS-UI/zoco_apps_qt.py files", "terminal": "gnome-terminal"}
        if ql in ("hi", "hello", "hey"):
            ans = "Hey Sarvam! 👋 Welcome to ZocoOS. Ask me any question, tell me to open an app (like 'open word'), check your battery/RAM, or ask me to write Python code!"
        elif "who are you" in ql or "your name" in ql:
            ans = "I am ZocoOS AI — your built-in personal assistant for ZocoOS GNU/Linux 1.0."
        elif "open " in ql:
            hit = next((k for k in apps if k in ql), None)
            if hit: subprocess.Popen(apps[hit], shell=True); ans = f"Opening {hit.title()} for you right now!"
            else: ans = "Which app would you like me to open? (Word, Excel, PowerPoint, Chrome, Files, or Terminal)"
        elif any(w in ql for w in ["ram", "memory", "disk", "storage", "battery", "system", "health"]):
            bat = subprocess.getoutput("cat /sys/class/power_supply/BAT*/capacity 2>/dev/null | head -n1") or "AC"
            ans = f"Here is your live ZocoOS status:\n🔋 Battery: {bat}%\n" + subprocess.getoutput("free -h | head -n 2 && df -h / | tail -n 1")
        elif "time" in ql or "date" in ql:
            ans = "Current date & time: " + subprocess.getoutput("date '+%A, %d %B %Y • %I:%M %p'")
        elif "code" in ql or "script" in ql or "python" in ql:
            self.last_code = ask_general_ai(f"Write clean Python code only for: {q}")
            ans = f"Here is your Python code (click 'Send to Code Studio' to run it):\n\n{self.last_code}"
        elif q.startswith("!"):
            ans = subprocess.getoutput(q[1:])
        else:
            ans = ask_general_ai(q, "\n".join(self.hist[-6:])); self.hist.append(f"User: {q}\nZocoOS AI: {ans}")
        self.chat.append(f"ZocoOS AI: {ans}")

    def to_studio(self):
        fp = f"{HOME}/Projects/ai_generated.py"; open(fp, "w").write(self.last_code or "print('Hello from Zoco AI!')\n")
        subprocess.Popen(["python3", f"{BASE}/zoco_apps_qt.py", "studio", fp])

class ZocoMedia(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowTitle("ZocoOS Media Player"); self.resize(620, 460); self.setStyleSheet(QSS); self.proc = None
        lay = QVBoxLayout(self); hdr = QLabel("🎵  ZocoOS Media  •  Music & Videos"); hdr.setStyleSheet("font-size:16px;font-weight:bold;color:#f472b6;"); lay.addWidget(hdr)
        self.lst = QListWidget(); lay.addWidget(self.lst); self.scan()
        ctl = QHBoxLayout()
        for lbl, fn in [("▶ Play", self.play), ("⏹ Stop", self.stop), ("➕ Open File", self.pick)]:
            b = QPushButton(lbl); b.clicked.connect(fn); ctl.addWidget(b)
        lay.addLayout(ctl)

    def scan(self):
        self.lst.clear()
        for sub in ["Music", "Videos"]:
            d = f"{HOME}/{sub}"
            if os.path.isdir(d):
                for f in os.listdir(d): self.lst.addItem(f"{d}/{f}")

    def play(self):
        self.stop(); it = self.lst.currentItem()
        if it: self.proc = subprocess.Popen(["ffplay", "-autoexit", it.text()])

    def stop(self):
        if self.proc: self.proc.terminate(); self.proc = None

    def pick(self):
        p, _ = QFileDialog.getOpenFileName(self, "Open Media", HOME)
        if p: self.lst.addItem(p)

app = QApplication(sys.argv); w = ZocoMedia() if len(sys.argv)>1 and sys.argv[1]=="media" else ZocoAI(); shell = wrap_zoco_window(w, w.windowTitle()); sys.exit(app.exec())
