import sys, os, json, time, getpass, shutil, random, string, subprocess
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QHBoxLayout, QVBoxLayout, QLabel,
                             QPushButton, QListWidget, QListWidgetItem, QTextEdit,
                             QLineEdit, QFrame, QFileDialog, QInputDialog, QMessageBox)
from PyQt6.QtCore import Qt, QTimer
from zoco_ai_panel import ZocoAIPanel, ask_general_ai
from zoco_auth_gate import ZocoServiceGateway

TEAM_DIR = "/var/lib/zoco-teams"
os.makedirs(os.path.join(TEAM_DIR, "files"), exist_ok=True)
USER = getpass.getuser()

class ZocoTeamsPro(QWidget):
    def __init__(self, active_user=None):
        global USER; USER = active_user or USER
        super().__init__()
        self.setWindowTitle("Zoco Teams — Collaboration & Meet Hub")
        self.resize(1120, 660)
        self.cur_chan = "general"
        self.last_count = -1
        self.setStyleSheet("""
            QWidget { background: #0b0f19; color: #f8fafc; font-family: Sans; }
            QFrame#Rail { background: #111827; border-right: 1px solid #1e293b; }
            QPushButton { background: #1e293b; color: #e2e8f0; border: 1px solid #334155; border-radius: 10px; padding: 8px 12px; font-weight: bold; text-align: left; }
            QPushButton:hover { border: 1px solid #6366f1; background: #262f45; }
            QTextEdit, QListWidget { background: #0f172a; border: 1px solid #1e293b; border-radius: 14px; padding: 10px; font-size: 13px; }
            QLineEdit { background: #1e293b; color: white; border: 1px solid #6366f1; border-radius: 12px; padding: 10px; font-size: 13px; }
        """)

        root = QHBoxLayout(self); root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)

        # Left Team Rail
        rail = QFrame(); rail.setObjectName("Rail"); rail.setFixedWidth(225)
        rl = QVBoxLayout(rail); rl.setContentsMargins(12, 14, 12, 14); rl.setSpacing(8)
        brand = QLabel("⊞  Zoco Teams  •  Workspace")
        brand.setStyleSheet("color:#818cf8;font-size:17px;font-weight:bold;padding:4px;")
        rl.addWidget(brand)

        meet_b = QPushButton("🎥  Start Instant Meet")
        meet_b.setStyleSheet("background:#6264a7;color:white;border:none;border-radius:8px;text-align:center;padding:11px;font-size:13px;")
        meet_b.clicked.connect(self.start_meet)
        rl.addWidget(meet_b)

        ch_lbl = QLabel("CHANNELS"); ch_lbl.setStyleSheet("color:#64748b;font-size:11px;font-weight:bold;padding-top:6px;")
        rl.addWidget(ch_lbl)

        self.chan_btns = {}
        for ch in ("general", "engineering", "design", "announcements"):
            b = QPushButton(f"#  {ch}")
            b.clicked.connect(lambda _, c=ch: self.switch_chan(c))
            rl.addWidget(b); self.chan_btns[ch] = b

        add_ch = QPushButton("＋  New Channel")
        add_ch.setStyleSheet("color:#38bdf8;border:1px dashed #38bdf8;")
        add_ch.clicked.connect(self.new_chan)
        rl.addWidget(add_ch)

        rl.addStretch()
        self.me_lbl = QLabel(f"● Online: @{USER}"); me_lbl = self.me_lbl
        sw_tb = QPushButton("🔄 Switch Account"); sw_tb.clicked.connect(self.switch_team_user); rl.addWidget(sw_tb)
        me_lbl.setStyleSheet("color:#34d399;font-size:12px;font-weight:bold;padding:4px;")
        rl.addWidget(me_lbl)
        root.addWidget(rail)

        # Center Chat & File Collaboration Area
        mid = QVBoxLayout(); mid.setContentsMargins(14, 12, 14, 12); mid.setSpacing(10)
        top = QHBoxLayout()
        self.hdr = QLabel("# general")
        self.hdr.setStyleSheet("color:#818cf8;font-size:16px;font-weight:bold;")
        sum_b = QPushButton("📋 AI Summary"); sum_b.setStyleSheet("background:#1e1b4b;color:#a5b4fc;border:1px solid #6366f1;"); sum_b.clicked.connect(lambda: self.run_team_ai("Summarize this channel discussion in concise bullet points."))
        act_b = QPushButton("✅ Action Items"); act_b.setStyleSheet("background:#1e1b4b;color:#38bdf8;border:1px solid #38bdf8;"); act_b.clicked.connect(lambda: self.run_team_ai("Extract clear action items and owners from this channel thread."))
        ann_b = QPushButton("📣 AI Announcement"); ann_b.setStyleSheet("background:#1e1b4b;color:#c084fc;border:1px solid #c084fc;"); ann_b.clicked.connect(lambda: self.run_team_ai("Draft a crisp professional team announcement based on recent messages."))
        share_b = QPushButton("📎 Share File"); share_b.clicked.connect(self.share_file)
        clr_b = QPushButton("🧹 Clear"); clr_b.clicked.connect(self.clear_chan)
        top.addWidget(self.hdr); top.addStretch(); top.addWidget(sum_b); top.addWidget(act_b); top.addWidget(ann_b); top.addWidget(share_b); top.addWidget(clr_b)
        mid.addLayout(top)

        self.feed = QTextEdit(); self.feed.setReadOnly(True)
        mid.addWidget(self.feed, 1)

        in_row = QHBoxLayout(); in_row.setSpacing(8)
        self.msg_in = QLineEdit(); self.msg_in.setPlaceholderText("Message #general — or type @ai <prompt> for instant AI reply...")
        self.msg_in.returnPressed.connect(self.send_msg)
        send_b = QPushButton("Send ➤"); send_b.setStyleSheet("background:#4f46e5;color:white;border:none;padding:10px 18px;")
        send_b.clicked.connect(self.send_msg)
        in_row.addWidget(self.msg_in, 1); in_row.addWidget(send_b)
        mid.addLayout(in_row)
        root.addLayout(mid, 1)

        # Right ZocoOS AI Panel (posts summaries/drafts straight into channel)
        self.ai = ZocoAIPanel(self.post_ai_msg, "#818cf8", self, lambda: self.feed.toPlainText(), "word")
        root.addWidget(self.ai)

        self.switch_chan("general")
        tm = QTimer(self); tm.timeout.connect(self.poll); tm.start(1500)

    def switch_team_user(self):
        gate = ZocoServiceGateway("Zoco Teams", "#818cf8", "Switch your Zoco Teams identity")
        if gate.exec() and gate.authed_user:
            global USER; USER = gate.authed_user
            self.me_lbl.setText(f"● Online: @{USER}")
            self.last_count = -1; self.poll()

    def chan_file(self):
        return os.path.join(TEAM_DIR, f"{self.cur_chan}.json")

    def load_msgs(self):
        p = self.chan_file()
        if not os.path.isfile(p):
            return [{"user": "ZocoOS", "ts": time.strftime("%I:%M %p"), "text": f"Welcome to #{self.cur_chan}! All ZocoOS users can collaborate here."}]
        try: return json.load(open(p))
        except Exception: return []

    def switch_chan(self, ch):
        self.cur_chan = ch; self.last_count = -1
        self.hdr.setText(f"#  {ch}")
        self.msg_in.setPlaceholderText(f"Message #{ch} — or type @ai <prompt>...")
        for k, b in self.chan_btns.items():
            b.setStyleSheet("background:#33345c;color:#ffffff;border-left:4px solid #7b83eb;border-radius:8px;" if k == ch else "")
        self.poll()

    def new_chan(self):
        nm, ok = QInputDialog.getText(self, "New Channel", "Channel name (e.g. sprint-1):")
        if ok and nm.strip():
            ch = nm.strip().lower().replace(" ", "-")
            if ch not in self.chan_btns:
                b = QPushButton(f"#  {ch}")
                b.clicked.connect(lambda _, c=ch: self.switch_chan(c))
                self.chan_btns[ch] = b
                self.findChild(QFrame, "Rail").layout().insertWidget(4 + len(self.chan_btns), b)
            self.switch_chan(ch)

    def poll(self):
        msgs = self.load_msgs()
        if len(msgs) == self.last_count: return
        self.last_count = len(msgs)
        html = []
        for m in msgs:
            col = "#38bdf8" if m["user"] == USER else "#c084fc"
            html.append(f"<div style='background:#1e2230;border-left:3px solid #6264a7;border-radius:10px;padding:10px 14px;margin:7px 0;'><b style='color:{col};'>@{m['user']}</b> <span style='color:#64748b;font-size:11px;'>{m['ts']}</span><br>{m['text']}</div>")
        self.feed.setHtml("".join(html))
        self.feed.verticalScrollBar().setValue(self.feed.verticalScrollBar().maximum())

    def append_entry(self, author, text):
        msgs = self.load_msgs()
        msgs.append({"user": author, "ts": time.strftime("%I:%M %p"), "text": text})
        json.dump(msgs, open(self.chan_file(), "w"), indent=2)
        self.poll()

    def run_team_ai(self, task):
        ctx = self.feed.toPlainText()[-2500:]
        self.append_entry("ZocoOS AI", "<i>✨ Analyzing channel thread...</i>")
        QApplication.processEvents()
        ans = ask_general_ai(f"Channel #{self.cur_chan} history:\n{ctx}\n\nTask: {task}")
        msgs = self.load_msgs()
        if msgs and "Analyzing channel thread" in msgs[-1].get("text", ""):
            msgs.pop()
        msgs.append({"user": "ZocoOS AI", "ts": time.strftime("%I:%M %p"), "text": ans.replace("\n", "<br>")})
        json.dump(msgs, open(self.chan_file(), "w"), indent=2)
        self.last_count = -1; self.poll()

    def send_msg(self):
        t = self.msg_in.text().strip()
        if not t: return
        self.msg_in.clear()
        self.append_entry(USER, t)
        if t.lower().startswith("@ai"):
            prompt = t[3:].strip() or "Summarize recent messages and suggest next steps."
            self.run_team_ai(prompt)

    def post_ai_msg(self, txt):
        clean = txt.strip().replace("\n", "<br>")
        if clean: self.append_entry("ZocoOS AI", clean)

    def share_file(self):
        fp, _ = QFileDialog.getOpenFileName(self, "Share File to Channel", os.path.expanduser("~/ZocoOS-Home"))
        if fp:
            dst = os.path.join(TEAM_DIR, "files", os.path.basename(fp))
            shutil.copy2(fp, dst)
            self.append_entry(USER, f"📎 Shared file: <b>{os.path.basename(fp)}</b> → <code>{dst}</code>")

    def clear_chan(self):
        if os.path.isfile(self.chan_file()): os.remove(self.chan_file())
        self.last_count = -1; self.poll()

    def start_meet(self):
        code = "".join(random.choices(string.ascii_lowercase + string.digits, k=10))
        url = f"https://jit.si{code}"
        QApplication.clipboard().setText(url)
        self.append_entry(USER, f"🎥 Started Instant Video Meet: <a href='{url}' style='color:#38bdf8;'>{url}</a> (Invite link copied!)")
        subprocess.Popen(["google-chrome", url])

if __name__ == "__main__":
    app = QApplication(sys.argv)
    gate = ZocoServiceGateway("Zoco Teams", "#818cf8", "Sign in to join your Zoco Teams channels")
    if not gate.exec() or not gate.authed_user: sys.exit(0)
    w = ZocoTeamsPro(gate.authed_user); w.show(); sys.exit(app.exec())
