p = "/home/sarvam/ZocoOS-UI/zoco_word_pro.py"
c = open(p).read()

c = c.replace('self.setWindowTitle("Zoco Word");', 'self.setWindowTitle("Zoco Word"); self.setWindowFlags(Qt.WindowType.FramelessWindowHint);')
btns = '''qa.addStretch()
        mb = QPushButton("—"); mb.setStyleSheet("color:white;font-size:12px;"); mb.clicked.connect(self.showMinimized); qa.addWidget(mb)
        mx = QPushButton("⬜"); mx.setStyleSheet("color:white;font-size:12px;"); mx.clicked.connect(lambda: self.showNormal() if self.isMaximized() else self.showMaximized()); qa.addWidget(mx)
        xb = QPushButton("✕"); xb.setStyleSheet("color:white;font-size:12px;"); xb.clicked.connect(self.close); qa.addWidget(xb)
        lay.addWidget(top)'''
c = c.replace('qa.addStretch(); lay.addWidget(top)', btns).replace('w.show();', 'w.showMaximized();')
open(p, "w").write(c)
print("Unified Zoco Word header with — ⬜ ✕ controls!")
