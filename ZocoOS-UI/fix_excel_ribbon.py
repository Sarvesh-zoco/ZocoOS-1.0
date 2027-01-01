p = "/home/sarvam/ZocoOS-UI/zoco_excel_pro.py"
c = open(p).read()

c = c.replace('rib.setFixedHeight(134);', 'rib.setFixedHeight(148);')
old_fn = '''        g_fn = make_group(hl, "Editing & AutoSum"); fnc = QVBoxLayout(); g_fn.addLayout(fnc)
        for lbl, op in [("∑ AutoSum", "SUM"), ("⌀ Average", "AVG"), ("▲ Max", "MAX"), ("▼ Min", "MIN")]:
            b = QPushButton(lbl); b.clicked.connect(lambda _, o=op: self.quick_formula(o)); fnc.addWidget(b)'''

new_fn = '''        g_fn = make_group(hl, "Editing & AutoSum"); fnc = QVBoxLayout(); g_fn.addLayout(fnc); rf1, rf2 = QHBoxLayout(), QHBoxLayout(); fnc.addLayout(rf1); fnc.addLayout(rf2)
        for i, (lbl, op) in enumerate([("∑ AutoSum", "SUM"), ("⌀ Average", "AVG"), ("▲ Max", "MAX"), ("▼ Min", "MIN")]):
            b = QPushButton(lbl); b.clicked.connect(lambda _, o=op: self.quick_formula(o)); (rf1 if i<2 else rf2).addWidget(b)'''

c = c.replace(old_fn, new_fn)
open(p, "w").write(c)
print("Fixed Editing & AutoSum 2x2 layout!")
