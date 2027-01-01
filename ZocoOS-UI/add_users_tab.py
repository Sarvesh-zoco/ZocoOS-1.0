import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_settings_qt.py")
c = open(p).read()

usr_tab = '''        # Users Tab
        ut = QWidget(); ul = QVBoxLayout(ut); ul.addWidget(QLabel("👤 Multi-User Account Manager"))
        ul.addWidget(QLabel("Existing Users: " + ", ".join([l.split(":")[0] for l in open("/etc/passwd") if int(l.split(":")[2]) >= 1000 and "nobody" not in l])))
        un = QLineEdit(); un.setPlaceholderText("New username (e.g. guest, alex)..."); ul.addWidget(un)
        up = QLineEdit(); up.setPlaceholderText("Password..."); up.setEchoMode(QLineEdit.EchoMode.Password); ul.addWidget(up)
        ub = QPushButton("➕ Create New User Account"); ub.clicked.connect(lambda: subprocess.Popen(f"echo '{up.text()}' | pkexec bash -c 'useradd -m -s /bin/bash {un.text()} && echo {un.text()}:{up.text()} | chpasswd'", shell=True))
        ul.addWidget(ub); ul.addStretch(); self.tabs.addTab(ut, "👤 Users")
        self.tabs.addTab('''

if "👤 Users" not in c:
    c = c.replace("        self.tabs.addTab(", usr_tab, 1)
    open(p, "w").write(c)
    print("Added Multi-User Account Manager to ZocoOS Settings!")
