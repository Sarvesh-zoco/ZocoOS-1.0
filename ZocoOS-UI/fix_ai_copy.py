import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_media_ai.py")
c = open(p).read()

c = c.replace('self.chat.setReadOnly(True);',
              'self.chat.setReadOnly(True); self.chat.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse | Qt.TextInteractionFlag.TextSelectableByKeyboard);')
c = c.replace('code_b = QPushButton("Send to Code Studio");',
              'cp_b = QPushButton("📋 Copy Reply"); cp_b.clicked.connect(lambda: QApplication.clipboard().setText(self.chat.textCursor().selectedText() or self.hist[-1].split("ZocoOS AI: ")[-1] if self.hist else "")); row.addWidget(cp_b)\n        code_b = QPushButton("Send to Code Studio");')

open(p, "w").write(c)
print("Enabled mouse text selection + '📋 Copy Reply' button in ZocoOS AI!")
