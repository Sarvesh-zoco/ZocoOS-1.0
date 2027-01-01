for fn in ["zoco_ppt_pro.py", "zoco_excel_pro.py"]:
    p = f"/home/sarvam/ZocoOS-UI/{fn}"
    c = open(p).read()
    btns = '''mb = QPushButton("—"); mb.setStyleSheet("color:white;font-size:12px;"); mb.clicked.connect(self.showMinimized); qa.addWidget(mb)
        mx = QPushButton("⬜"); mx.setStyleSheet("color:white;font-size:12px;"); mx.clicked.connect(lambda: self.showNormal() if self.isMaximized() else self.showMaximized()); qa.addWidget(mx)
        xb = QPushButton("✕");'''
    c = c.replace('xb = QPushButton("✕");', btns)
    c = c.replace('w.show();', 'w.showMaximized();')
    open(p, "w").write(c)
print("Added Minimize (—), Maximize/Restore (⬜) & Close (✕) to Zoco PowerPoint and Zoco Excel!")
