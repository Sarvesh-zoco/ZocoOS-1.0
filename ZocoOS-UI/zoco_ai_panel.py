import os, json, urllib.request
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QTextEdit, QLineEdit, QFrame, QInputDialog)
from PyQt6.QtCore import Qt

CFG_FILE = os.path.expanduser("~/ZocoOS-UI/ai_config.json")

def ask_general_ai(prompt, context="", mode="general"):
    p = prompt.strip()
    cfg = json.load(open(CFG_FILE)) if os.path.isfile(CFG_FILE) else {}
    api_key = cfg.get("gemini_key", "").strip()
    full_p = f"Context:\n{context[:2500]}\n\nRequest: {p}" if context.strip() else p

    if api_key:
        try:
            url = f"https://googleapis.com{api_key}"
            body = json.dumps({"contents": [{"parts": [{"text": full_p}]}]}).encode()
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=15) as r:
                res = json.loads(r.read().decode())
                return res["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            pass

    try:
        body = json.dumps({"model": "llama3.2", "prompt": full_p, "stream": False}).encode()
        req = urllib.request.Request("http://127.0.0", data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=4) as r:
            return json.loads(r.read().decode()).get("response", "")
    except Exception:
        nl = chr(10)
        if any(k in p.lower() for k in ("resume", "cv")):
            return (
                f"SARVESH MAHADEVAN{nl}"
                f"Chennai, Tamil Nadu, India  |  sarvam@zoco.com{nl}{nl}"
                f"OBJECTIVE{nl}"
                f"Motivated Computer Science student and developer of ZocoOS GNU/Linux 1.0.{nl}{nl}"
                f"EDUCATION{nl}"
                f"B.E. / B.Tech in Computer Science & Engineering{nl}{nl}"
                f"PROJECTS{nl}"
                f"• ZocoOS GNU/Linux 1.0: Built a lightweight (11 GB) student Linux workstation powered by the Linux kernel with a custom PyQt6 desktop shell and Office/Teams/AI suite.{nl}{nl}"
                f"TECHNICAL SKILLS{nl}"
                f"• Python 3, PyQt6, C/C++, Bash Scripting, Linux Kernel & System Administration, Git"
            )
        if "cover letter" in p.lower():
            return f"Dear Hiring Manager,{nl}{nl}I am excited to apply for this role. As the creator of ZocoOS GNU/Linux 1.0, I bring hands-on experience in Python, Linux systems, and user-focused UI engineering.{nl}{nl}Sincerely,{nl}Sarvesh Mahadevan"
        return f"ZocoOS AI Draft ({p}):{nl}{nl}1. Overview & Key Points{nl}2. Structured Content Ready to Edit{nl}3. Actionable Summary{nl}{nl}(Click 'Insert' below to add this into your document, or click '⚙ Key' for live Gemini AI.)"

class ZocoAIPanel(QFrame):
    def __init__(self, on_insert=None, accent="#38bdf8", parent=None, get_ctx=None, mode="general"):
        super().__init__(parent)
        self.on_insert = on_insert
        self.get_ctx = get_ctx
        self.mode = mode
        self.last_reply = ""
        self.setFixedWidth(310)
        self.setStyleSheet(f"QFrame{{background:#0f172a;border:1px solid #1e293b;border-radius:16px;}} QLabel{{border:none;color:#f8fafc;}} QTextEdit{{background:#090d16;color:#e2e8f0;border:1px solid #1e293b;border-radius:10px;padding:8px;font-size:12px;}} QLineEdit{{background:#090d16;color:white;border:1px solid #334155;border-radius:10px;padding:7px 10px;font-size:12px;}} QPushButton{{background:#1e293b;color:{accent};border:1px solid #334155;border-radius:9px;padding:6px 10px;font-weight:bold;font-size:11px;}} QPushButton:hover{{border:1px solid {accent};}}")

        l = QVBoxLayout(self); l.setContentsMargins(12, 12, 12, 12); l.setSpacing(8)
        top = QHBoxLayout()
        hdr = QLabel("✨  ZocoOS AI"); hdr.setStyleSheet(f"color:{accent};font-size:14px;font-weight:bold;")
        key_b = QPushButton("⚙ Key"); key_b.clicked.connect(self.set_key)
        top.addWidget(hdr); top.addStretch(); top.addWidget(key_b); l.addLayout(top)

        self.out = QTextEdit(); self.out.setReadOnly(True)
        self.out.setPlaceholderText("Ask ZocoOS AI to build a resume, summarize notes, write code, or draft slides...")
        l.addWidget(self.out, 1)

        self.inp = QLineEdit(); self.inp.setPlaceholderText("Ask AI anything...")
        self.inp.returnPressed.connect(self.send_prompt)
        l.addWidget(self.inp)

        brow = QHBoxLayout()
        ask_b = QPushButton("Ask AI ➤"); ask_b.clicked.connect(self.send_prompt)
        ins_b = QPushButton("＋ Insert"); ins_b.clicked.connect(self.insert_reply)
        brow.addWidget(ask_b)
        if self.on_insert: brow.addWidget(ins_b)
        l.addLayout(brow)

    def set_key(self):
        k, ok = QInputDialog.getText(self, "Gemini API Key", "Paste free Google AI Studio Gemini Key:", QLineEdit.EchoMode.Password)
        if ok and k.strip():
            os.makedirs(os.path.dirname(CFG_FILE), exist_ok=True)
            json.dump({"gemini_key": k.strip()}, open(CFG_FILE, "w"))
            self.out.append("\n[Connected Gemini API Key!]\n")

    def send_prompt(self):
        q = self.inp.text().strip()
        if not q: return
        self.inp.clear()
        ctx = self.get_ctx() if self.get_ctx else ""
        ans = ask_general_ai(q, ctx, self.mode)
        self.last_reply = ans
        self.out.append(f"You: {q}\nZocoOS AI:\n{ans}\n{'-'*28}\n")

    def insert_reply(self):
        if self.on_insert and self.last_reply:
            self.on_insert(self.last_reply)

if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    w = ZocoAIPanel(); w.setWindowTitle("ZocoOS AI Assistant"); w.resize(420, 560); w.show()
    sys.exit(app.exec())
