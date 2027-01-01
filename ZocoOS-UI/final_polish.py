import os
p = os.path.expanduser("~/ZocoOS-UI/zoco_qt_desktop.py")
c = open(p).read()

ai_dock = '''        aib = QPushButton(); aib.setIcon(get_icon("ZocoOS AI")); aib.setIconSize(QSize(32, 32)); aib.setToolTip("ZocoOS AI"); aib.setStyleSheet("QPushButton{background:transparent;border:none;padding:4px;border-radius:10px;}QPushButton:hover{background:rgba(255,255,255,0.14);}")
        aib.clicked.connect(lambda: subprocess.Popen(["python3", f"{BASE}/zoco_media_ai.py", "ai"])); bdl.addWidget(aib)
        wb = QPushButton("🪟");'''

if 'get_icon("ZocoOS AI")' not in c:
    c = c.replace('        wb = QPushButton("🪟");', ai_dock)
    open(p, "w").write(c)
    print("Pinned ZocoOS AI neural logo to the Floating Bottom Dock!")
else:
    print("ZocoOS AI logo already pinned!")
