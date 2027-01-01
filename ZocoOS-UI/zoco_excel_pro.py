from zoco_ai_panel import ZocoAIPanel
import sys, os, csv
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem,
                             QFileDialog, QFontComboBox, QSpinBox, QColorDialog, QTabWidget, QLabel, QLineEdit, QFrame)
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt

HOME = os.path.expanduser("~/ZocoOS-Home")
QSS = """
QWidget { background: #f3f2f1; color: #262626; font-family: Sans; }
QWidget#TopBar { background: #217346; }
QTabWidget::pane { background: #f3f2f1; border: none; border-bottom: 1px solid #d1d1d1; }
QTabBar { background: #217346; }
QTabBar::tab { background: #217346; color: #ffffff; padding: 6px 16px; font-size: 12px; }
QTabBar::tab:selected { background: #f3f2f1; color: #217346; font-weight: bold; }
QFrame#Grp { background: #f3f2f1; border-right: 1px solid #d2d0ce; padding: 0 6px; }
QPushButton { background: transparent; color: #262626; border: 1px solid transparent; border-radius: 3px; padding: 3px 6px; font-size: 11px; }
QPushButton:hover { background: #e1dfdd; border: 1px solid #c8c6c4; }
QTableWidget { background: #ffffff; color: #000000; gridline-color: #d4d4d4; selection-background-color: #e2efda; selection-color: #000000; }
QHeaderView::section { background: #f3f2f1; color: #484644; border: 1px solid #d4d4d4; font-weight: bold; }
QLabel { background: transparent; }
"""
def make_group(parent_lay, title):
    box = QFrame(); box.setObjectName("Grp"); vl = QVBoxLayout(box); vl.setContentsMargins(4, 3, 6, 2); vl.setSpacing(2)
    body = QHBoxLayout(); body.setSpacing(4); vl.addLayout(body)
    lbl = QLabel(title); lbl.setAlignment(Qt.AlignmentFlag.AlignCenter); lbl.setStyleSheet("color:#605e5c;font-size:10px;"); vl.addWidget(lbl)
    parent_lay.addWidget(box); return body

class ZocoExcelPro(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowTitle("Zoco Excel"); self.setWindowFlags(Qt.WindowType.FramelessWindowHint); self.resize(1240, 840); self.setStyleSheet(QSS); self.raw = {}
        lay = QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(0)
        top = QWidget(); top.setObjectName("TopBar"); qa = QHBoxLayout(top); qa.setContentsMargins(8, 4, 8, 2)
        for lbl, fn in [("💾", self.save), ("📂", self.load), ("🧹 Clear", self.clear_all)]:
            b = QPushButton(lbl); b.setStyleSheet("color:white;font-size:12px;"); b.clicked.connect(fn); qa.addWidget(b)
        qa.addStretch(); self.doc_lbl = QLabel("Book1 - Zoco Excel"); self.doc_lbl.setStyleSheet("color:white;font-size:12px;font-weight:bold;"); qa.addWidget(self.doc_lbl); qa.addStretch(); mb = QPushButton("—"); mb.setStyleSheet("color:white;font-size:12px;"); mb.clicked.connect(self.showMinimized); qa.addWidget(mb)
        mx = QPushButton("⬜"); mx.setStyleSheet("color:white;font-size:12px;"); mx.clicked.connect(lambda: self.showNormal() if self.isMaximized() else self.showMaximized()); qa.addWidget(mx)
        xb = QPushButton("✕"); xb.setStyleSheet("color:white;font-weight:bold;padding:2px 8px;"); xb.clicked.connect(self.close); qa.addWidget(xb); lay.addWidget(top)

        rib = QTabWidget(); rib.setFixedHeight(148); lay.addWidget(rib)
        tabs = {k: QWidget() for k in ["File", "Home", "Insert", "Formulas", "Data"]}
        for k, w in tabs.items(): w.setStyleSheet("background:#f3f2f1;"); rib.addTab(w, k)
        rib.setCurrentIndex(1)
        fl, hl, il, fml, dl = [QHBoxLayout(tabs[k]) for k in ["File", "Home", "Insert", "Formulas", "Data"]]

        g_clip = make_group(hl, "Clipboard")
        pb = QPushButton("📋\nPaste"); pb.setMinimumHeight(60); pb.clicked.connect(self.paste_cell); g_clip.addWidget(pb)
        cc = QVBoxLayout(); g_clip.addLayout(cc)
        for lbl, fn in [("✂ Cut", self.cut_cell), ("📄 Copy", self.copy_cell)]:
            b = QPushButton(lbl); b.clicked.connect(fn); cc.addWidget(b)

        g_font = make_group(hl, "Font"); fc = QVBoxLayout(); g_font.addLayout(fc); r1, r2 = QHBoxLayout(), QHBoxLayout(); fc.addLayout(r1); fc.addLayout(r2)
        self.ff = QFontComboBox(); self.ff.setFixedWidth(145); self.ff.setStyleSheet("background:white;border:1px solid #c8c6c4;"); r1.addWidget(self.ff)
        self.sz = QSpinBox(); self.sz.setRange(8, 48); self.sz.setValue(11); self.sz.setStyleSheet("background:white;border:1px solid #c8c6c4;"); r1.addWidget(self.sz)
        for lbl, fn in [("B", lambda: self.style_sel(bold=True)), ("I", lambda: self.style_sel(italic=True)), ("🪣 Fill", self.fill_sel), ("A🎨", self.fg_sel)]:
            b = QPushButton(lbl); b.clicked.connect(fn); r2.addWidget(b)

        g_al = make_group(hl, "Alignment"); ac = QVBoxLayout(); g_al.addLayout(ac)
        for lbl, al in [("⬅ Left", Qt.AlignmentFlag.AlignLeft), ("⬌ Center", Qt.AlignmentFlag.AlignCenter), ("➡ Right", Qt.AlignmentFlag.AlignRight)]:
            b = QPushButton(lbl); b.clicked.connect(lambda _, a=al: self.align_sel(a)); ac.addWidget(b)

        g_num = make_group(hl, "Number"); nc = QVBoxLayout(); g_num.addLayout(nc)
        for lbl, fmt in [("$ Currency", "${:.2f}"), ("% Percent", "{:.1f}%"), ("0.00 Decimal", "{:.2f}")]:
            b = QPushButton(lbl); b.clicked.connect(lambda _, f=fmt: self.num_fmt(f)); nc.addWidget(b)

        g_fn = make_group(hl, "Editing & AutoSum"); fnc = QVBoxLayout(); g_fn.addLayout(fnc); rf1, rf2 = QHBoxLayout(), QHBoxLayout(); fnc.addLayout(rf1); fnc.addLayout(rf2)
        for i, (lbl, op) in enumerate([("∑ AutoSum", "SUM"), ("⌀ Average", "AVG"), ("▲ Max", "MAX"), ("▼ Min", "MIN")]):
            b = QPushButton(lbl); b.clicked.connect(lambda _, o=op: self.quick_formula(o)); (rf1 if i<2 else rf2).addWidget(b)
        hl.addStretch()

        for lbl, fn in [("📂 Open CSV", self.load), ("💾 Save CSV", self.save)]:
            b = QPushButton(lbl); b.clicked.connect(fn); fl.addWidget(b)
        fl.addStretch()
        for lbl, fn in [("➕ Insert Row", lambda: self.tbl.insertRow(max(0, self.tbl.currentRow()))), ("➕ Insert Col", lambda: self.tbl.insertColumn(max(0, self.tbl.currentColumn())))]:
            b = QPushButton(lbl); b.clicked.connect(fn); il.addWidget(b)
        il.addStretch()
        for lbl, op in [("∑ SUM", "SUM"), ("AVERAGE", "AVG"), ("COUNT", "COUNT"), ("MAX", "MAX"), ("MIN", "MIN")]:
            b = QPushButton(lbl); b.clicked.connect(lambda _, o=op: self.quick_formula(o)); fml.addWidget(b)
        fml.addStretch()
        for lbl, asc in [("↑ Sort A-Z", True), ("↓ Sort Z-A", False)]:
            b = QPushButton(lbl); b.clicked.connect(lambda _, a=asc: self.tbl.sortItems(max(0, self.tbl.currentColumn()), Qt.SortOrder.AscendingOrder if a else Qt.SortOrder.DescendingOrder)); dl.addWidget(b)
        dl.addStretch()
        fb = QHBoxLayout(); fb.setContentsMargins(6, 4, 6, 4); fb.setSpacing(6)
        self.cell_box = QLabel("A1"); self.cell_box.setFixedWidth(54); self.cell_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cell_box.setStyleSheet("background:white;border:1px solid #c8c6c4;padding:3px;font-weight:bold;"); fb.addWidget(self.cell_box)
        fx_lbl = QLabel("fx"); fx_lbl.setStyleSheet("color:#217346;font-weight:bold;font-style:italic;font-size:13px;"); fb.addWidget(fx_lbl)
        self.fx = QLineEdit(); self.fx.setStyleSheet("background:white;border:1px solid #c8c6c4;padding:3px 6px;"); self.fx.returnPressed.connect(self.apply_fx); fb.addWidget(self.fx); lay.addLayout(fb)

        self.tbl = QTableWidget(500, 26); self.tbl.setHorizontalHeaderLabels([chr(65+i) for i in range(26)])
        self.tbl.currentCellChanged.connect(self.on_sel); self.tbl.cellChanged.connect(self.on_edit); self.tbl.verticalScrollBar().valueChanged.connect(lambda v: self.tbl.setRowCount(self.tbl.rowCount()+200) if v > self.tbl.verticalScrollBar().maximum()-15 else None); bod = QHBoxLayout(); bod.addWidget(self.tbl, 1); self.ai = ZocoAIPanel(self.ai_apply_excel, '#217346', self, self.ai_excel_ctx, 'excel'); bod.addWidget(self.cop if hasattr(self,'cop') else self.ai); lay.addLayout(bod, 1)

        sb = QHBoxLayout(); sb.setContentsMargins(8, 3, 8, 3)
        s1 = QPushButton("Sheet1"); s1.setStyleSheet("background:white;color:#217346;font-weight:bold;border-bottom:2px solid #217346;"); sb.addWidget(s1)
        self.stat = QLabel("Ready   |   Tip: Type =SUM(A1:A5) or select cells and click AutoSum"); self.stat.setStyleSheet("color:#484644;font-size:11px;"); sb.addStretch(); sb.addWidget(self.stat); lay.addLayout(sb)

    def ai_apply_excel(self, txt):
        sr, sc = max(0, self.tbl.currentRow()), max(0, self.tbl.currentColumn())
        lines = [l.strip() for l in txt.replace("```", "").splitlines() if l.strip() and not set(l.strip()) <= set("|-: ")]
        for r_off, line in enumerate(lines):
            parts = [p.strip() for p in (line.split("|") if "|" in line else line.split(","))]
            if parts and parts[0] == "": parts = parts[1:]
            if parts and parts[-1] == "": parts = parts[:-1]
            for c_off, val in enumerate(parts):
                if sr + r_off >= self.tbl.rowCount(): self.tbl.insertRow(self.tbl.rowCount())
                if sc + c_off >= self.tbl.columnCount(): self.tbl.insertColumn(self.tbl.columnCount())
                self.tbl.setItem(sr + r_off, sc + c_off, QTableWidgetItem(val))
        self.recalc()

    def ai_excel_ctx(self):
        out = []
        for r in range(min(30, self.tbl.rowCount())):
            row_vals = [self.raw.get((r, c), self.tbl.item(r, c).text() if self.tbl.item(r, c) else "") for c in range(min(12, self.tbl.columnCount()))]
            if any(row_vals): out.append(f"Row {r+1}: " + " | ".join(row_vals))
        return "\n".join(out)

    def on_sel(self, r, c, pr, pc):
        self.cell_box.setText(f"{chr(65+c)}{r+1}"); it = self.tbl.item(r, c)
        self.fx.setText(self.raw.get((r, c), it.text() if it else ""))
        nums = [float(i.text().replace("$","").replace("%","")) for i in self.tbl.selectedItems() if i.text().replace("$","").replace("%","").replace(".","",1).replace("-","",1).isdigit()]
        if len(nums) > 1: self.stat.setText(f"Average: {sum(nums)/len(nums):.2f}   |   Count: {len(nums)}   |   Sum: {sum(nums):.2f}")

    def apply_fx(self):
        r, c = max(0, self.tbl.currentRow()), max(0, self.tbl.currentColumn())
        self.tbl.setItem(r, c, QTableWidgetItem(self.fx.text()))

    def on_edit(self, r, c):
        it = self.tbl.item(r, c)
        if it and it.text().startswith("="): self.raw[(r, c)] = it.text()
        elif (r, c) in self.raw: del self.raw[(r, c)]
        self.recalc()

    def recalc(self):
        self.tbl.blockSignals(True)
        for (r, c), expr in self.raw.items():
            try:
                fn, rng = expr[1:].upper().split("("); a, b = rng.rstrip(")").split(":")
                c1, r1, c2, r2 = ord(a[0])-65, int(a[1:])-1, ord(b[0])-65, int(b[1:])-1
                vals = [float(self.tbl.item(x, y).text().replace("$","").replace("%","")) for x in range(r1, r2+1) for y in range(c1, c2+1) if self.tbl.item(x, y) and self.tbl.item(x, y).text().replace("$","").replace("%","").replace(".","",1).replace("-","",1).isdigit()]
                res = sum(vals) if fn=="SUM" else (sum(vals)/len(vals) if fn=="AVG" and vals else (len(vals) if fn=="COUNT" else (min(vals) if fn=="MIN" and vals else (max(vals) if vals else 0))))
                self.tbl.setItem(r, c, QTableWidgetItem(f"{res:g}"))
            except Exception: pass
        self.tbl.blockSignals(False)

    def quick_formula(self, op):
        sel = self.tbl.selectedRanges()
        if not sel: return
        rg = sel[0]; r_t = rg.bottomRow() + 1; c_t = rg.leftColumn()
        self.tbl.setItem(r_t, c_t, QTableWidgetItem(f"={op}({chr(65+rg.leftColumn())}{rg.topRow()+1}:{chr(65+rg.rightColumn())}{rg.bottomRow()+1})"))

    def style_sel(self, bold=False, italic=False):
        for it in self.tbl.selectedItems():
            f = it.font(); f.setBold(not f.bold() if bold else f.bold()); f.setItalic(not f.italic() if italic else f.italic()); it.setFont(f)
    def fill_sel(self):
        c = QColorDialog.getColor(); [it.setBackground(c) for it in self.tbl.selectedItems()] if c.isValid() else None
    def fg_sel(self):
        c = QColorDialog.getColor(); [it.setForeground(c) for it in self.tbl.selectedItems()] if c.isValid() else None
    def align_sel(self, al):
        [it.setTextAlignment(int(al | Qt.AlignmentFlag.AlignVCenter)) for it in self.tbl.selectedItems()]
    def num_fmt(self, fmt):
        for it in self.tbl.selectedItems():
            try: it.setText(fmt.format(float(it.text().replace("$","").replace("%",""))))
            except Exception: pass
    def copy_cell(self):
        it = self.tbl.currentItem(); QApplication.clipboard().setText(it.text() if it else "")
    def cut_cell(self): self.copy_cell(); self.tbl.currentItem().setText("") if self.tbl.currentItem() else None
    def paste_cell(self):
        r, c = max(0, self.tbl.currentRow()), max(0, self.tbl.currentColumn()); self.tbl.setItem(r, c, QTableWidgetItem(QApplication.clipboard().text()))
    def clear_all(self): self.raw.clear(); self.tbl.clearContents()
    def save(self):
        p, _ = QFileDialog.getSaveFileName(self, "Save Workbook", f"{HOME}/Documents/Book1.csv", "CSV (*.csv)")
        if p:
            with open(p, "w", newline="") as f:
                w = csv.writer(f)
                for r in range(self.tbl.rowCount()): w.writerow([self.tbl.item(r, c).text() if self.tbl.item(r, c) else "" for c in range(26)])
            self.doc_lbl.setText(f"{os.path.basename(p)} - Excel")
    def load(self):
        p, _ = QFileDialog.getOpenFileName(self, "Open Workbook", f"{HOME}/Documents", "CSV (*.csv)")
        if p:
            for r, row in enumerate(csv.reader(open(p))):
                if r >= self.tbl.rowCount(): self.tbl.setRowCount(r+50)
                for c, val in enumerate(row[:26]): self.tbl.setItem(r, c, QTableWidgetItem(val))
            self.doc_lbl.setText(f"{os.path.basename(p)} - Excel")

app = QApplication(sys.argv); w = ZocoExcelPro(); w.showMaximized(); sys.exit(app.exec())
