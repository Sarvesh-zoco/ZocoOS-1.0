p = "/home/sarvam/ZocoOS-UI/zoco_word_pro.py"
c = open(p).read()

c = c.replace("QSpinBox, QColorDialog", "QSpinBox, QColorDialog, QScrollArea")
old_mid = '''        mid.addStretch(); self.ed = QTextEdit(); self.ed.setObjectName("Page"); self.ed.setFixedWidth(816)
        self.ed.textChanged.connect(self.upd_stat); self.ed.cursorPositionChanged.connect(self.sync_btns); mid.addWidget(self.ed); mid.addStretch(); lay.addLayout(mid, 1)'''

new_mid = '''        sc = QScrollArea(); sc.setWidgetResizable(True); sc.setStyleSheet("QScrollArea{background:#e6e6e6;border:none;}")
        pg_box = QWidget(); pg_box.setStyleSheet("background:#e6e6e6;"); pl = QHBoxLayout(pg_box); pl.setContentsMargins(0, 12, 0, 24)
        self.ed = QTextEdit(); self.ed.setObjectName("Page"); self.ed.setFixedSize(794, 1123)
        self.ed.textChanged.connect(self.upd_stat); self.ed.cursorPositionChanged.connect(self.sync_btns)
        pl.addStretch(); pl.addWidget(self.ed); pl.addStretch(); sc.setWidget(pg_box); mid.addWidget(sc); lay.addLayout(mid, 1)'''

c = c.replace(old_mid, new_mid)
c = c.replace('self.ed.setFixedWidth(int(816*v/100))', 'self.ed.setFixedSize(int(794*v/100), int(1123*v/100))')
open(p, "w").write(c)
print("Upgraded to true 794x1123 A4 sheet inside a scrollable Word workspace!")
