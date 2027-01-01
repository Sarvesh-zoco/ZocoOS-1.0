p = "/home/sarvam/ZocoOS-UI/zoco_greeter.py"
c = open(p).read()

old_fields = '        self.pw = QLineEdit(); self.pw.setEchoMode(QLineEdit.EchoMode.Password); self.pw.setPlaceholderText("Password"); l.addWidget(self.pw)'
new_fields = old_fields + '\n        self.sec = QLineEdit(); self.sec.setEchoMode(QLineEdit.EchoMode.Password); self.sec.setPlaceholderText("Admin Security Code (sarvam password)"); l.addWidget(self.sec)'

old_create = '''    def create_user(self):
        u = self.un.text().strip().lower(); p = self.pw.text(); full = self.fn.text().strip() or u
        if not u.isalnum() or not p:
            QMessageBox.warning(self, "Invalid Input", "Enter a valid alphanumeric username and password."); return'''

new_create = '''    def create_user(self):
        u = self.un.text().strip().lower(); p = self.pw.text(); sec = self.sec.text(); full = self.fn.text().strip() or u
        if not u.isalnum() or not p or not sec:
            QMessageBox.warning(self, "Invalid Input", "Fill in username, password, and the Admin Security Code."); return
        auth = subprocess.run(["su", "-c", "true", "sarvam"], input=(sec + "\\n").encode(), stderr=subprocess.DEVNULL)
        if auth.returncode != 0:
            QMessageBox.critical(self, "Security Code Rejected", "Invalid Admin Security Code! Account creation denied."); self.sec.clear(); return'''

c = c.replace('self.setFixedSize(380, 320)', 'self.setFixedSize(390, 370)')
c = c.replace(old_fields, new_fields).replace(old_create, new_create)
open(p, "w").write(c)
