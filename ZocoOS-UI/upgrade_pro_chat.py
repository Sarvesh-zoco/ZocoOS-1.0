import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_media_ai.py")
c = open(p).read()

c = c.replace('self.last_code = ""', 'self.last_code = ""; self.hist = []')
c = c.replace('any(w == ql or ql.startswith(w+" ") for w in ["hi", "hello", "hey", "yo"])', 'ql in ("hi", "hello", "hey")')
c = c.replace('ans = ask_general_ai(q)', 'ans = ask_general_ai(q, "\\n".join(self.hist[-6:])); self.hist.append(f"User: {q}\\nZocoOS AI: {ans}")')
c = c.replace('code_b = QPushButton("Send to Code Studio");',
              'key_b = QPushButton("⚙ API Key"); key_b.clicked.connect(lambda: open(os.path.expanduser("~/ZocoOS-UI/ai_key.txt"),"w").write(__import__("PyQt6.QtWidgets").QInputDialog.getText(self,"ZocoOS AI","Paste Gemini API Key:")[0].strip())); row.addWidget(key_b)\n        code_b = QPushButton("Send to Code Studio");')

open(p, "w").write(c)
print("Upgraded ZocoOS AI to multi-turn Qwen-14B / Gemini-2.5-Flash engine!")
