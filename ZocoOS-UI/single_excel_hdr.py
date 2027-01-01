p = "/home/sarvam/ZocoOS-UI/zoco_excel_pro.py"
c = open(p).read()

c = c.replace('self.setWindowTitle("Zoco Excel");',
              'self.setWindowTitle("Zoco Excel"); self.setWindowFlags(Qt.WindowType.FramelessWindowHint);')
c = c.replace('self.doc_lbl = QLabel("Book1 - Excel");',
              'self.doc_lbl = QLabel("Book1 - Zoco Excel");')
c = c.replace('qa.addStretch(); lay.addWidget(top)',
              'qa.addStretch(); xb = QPushButton("✕"); xb.setStyleSheet("color:white;font-weight:bold;padding:2px 8px;"); xb.clicked.connect(self.close); qa.addWidget(xb); lay.addWidget(top)')

open(p, "w").write(c)
print("Unified Zoco Excel titlebar into one single #217346 green header!")
