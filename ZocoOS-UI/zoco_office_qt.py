import sys, os, csv
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTextEdit,
                             QFileDialog, QFontComboBox, QSpinBox, QTableWidget, QTableWidgetItem, QLabel, QLineEdit)
from PyQt6.QtGui import QFont, QTextDocument
from PyQt6.QtPrintSupport import QPrinter

HOME = os.path.expanduser("~/ZocoOS-Home")
QSS = """
QWidget { background: #0d0f14; color: #f8fafc; font-family: Sans; }
QPushButton { background: #1e2330; border: 1px solid #2e3440; border-radius: 8px; padding: 5px 11px; font-weight: bold; }
QPushButton:hover { border: 1px solid #38bdf8; background: #262d3d; }
QTextEdit, QTableWidget { background: #141821; border: 1px solid #262d3d; border-radius: 12px; font-size: 13px; }
"""

class ZocoWord(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowTitle("Zoco Word"); self.resize(860, 620); self.setStyleSheet(QSS); self.fp = ""
        lay = QVBoxLayout(self); bar = QHBoxLayout()
        for lbl, fn in [("B", self.bold), ("I", self.italic), ("U", self.under), ("Open", self.load), ("Save", self.save), ("Export PDF", self.pdf)]:
            b = QPushButton(lbl); b.clicked.connect(fn); bar.addWidget(b)
        self.sz = QSpinBox(); self.sz.setRange(8, 48); self.sz.setValue(13); self.sz.valueChanged.connect(lambda v: self.ed.setFontPointSize(v)); bar.addWidget(self.sz)
        bar.addStretch(); lay.addLayout(bar); self.ed = QTextEdit(); lay.addWidget(self.ed)
    def bold(self): self.ed.setFontWeight(QFont.Weight.Normal if self.ed.fontWeight()==QFont.Weight.Bold else QFont.Weight.Bold)
    def italic(self): self.ed.setFontItalic(not self.ed.fontItalic())
    def under(self): self.ed.setFontUnderline(not self.ed.fontUnderline())
    def save(self):
        if not self.fp: self.fp, _ = QFileDialog.getSaveFileName(self, "Save Document", f"{HOME}/Documents/doc.html", "Zoco Doc (*.html *.txt)")
        if self.fp: open(self.fp, "w").write(self.ed.toHtml() if self.fp.endswith(".html") else self.ed.toPlainText())
    def load(self):
        p, _ = QFileDialog.getOpenFileName(self, "Open Document", f"{HOME}/Documents", "Docs (*.html *.txt)")
        if p: self.fp = p; txt = open(p).read(); self.ed.setHtml(txt) if p.endswith(".html") else self.ed.setPlainText(txt)
    def pdf(self):
        p, _ = QFileDialog.getSaveFileName(self, "Export PDF", f"{HOME}/Documents/doc.pdf", "PDF (*.pdf)")
        if p: pr = QPrinter(); pr.setOutputFormat(QPrinter.OutputFormat.PdfFormat); pr.setOutputFileName(p); self.ed.document().print(pr)

class ZocoExcel(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowTitle("Zoco Excel"); self.resize(900, 600); self.setStyleSheet(QSS); self.raw = {}
        lay = QVBoxLayout(self); bar = QHBoxLayout()
        for lbl, fn in [("Open CSV", self.load), ("Save CSV", self.save), ("Recalculate (=SUM/=AVG)", self.calc)]:
            b = QPushButton(lbl); b.clicked.connect(fn); bar.addWidget(b)
        bar.addStretch(); lay.addLayout(bar)
        self.tbl = QTableWidget(30, 12); self.tbl.setHorizontalHeaderLabels([chr(65+i) for i in range(12)])
        self.tbl.cellChanged.connect(self.on_edit); lay.addWidget(self.tbl)

    def on_edit(self, r, c):
        it = self.tbl.item(r, c)
        if it and it.text().startswith("="): self.raw[(r, c)] = it.text(); self.calc()

    def calc(self):
        self.tbl.blockSignals(True)
        for (r, c), expr in self.raw.items():
            try:
                fn, rng = expr[1:].upper().split("("); a, b = rng.rstrip(")").split(":")
                c1, r1, c2, r2 = ord(a[0])-65, int(a[1:])-1, ord(b[0])-65, int(b[1:])-1
                vals = [float(self.tbl.item(x, y).text()) for x in range(r1, r2+1) for y in range(c1, c2+1) if self.tbl.item(x, y) and self.tbl.item(x, y).text().replace(".","",1).isdigit()]
                res = sum(vals) if fn=="SUM" else (sum(vals)/len(vals) if fn=="AVG" and vals else (min(vals) if fn=="MIN" and vals else max(vals)))
                self.tbl.setItem(r, c, QTableWidgetItem(f"{res:.2f}"))
            except Exception: pass
        self.tbl.blockSignals(False)

    def save(self):
        p, _ = QFileDialog.getSaveFileName(self, "Save Sheet", f"{HOME}/Documents/sheet.csv", "CSV (*.csv)")
        if p:
            with open(p, "w", newline="") as f:
                w = csv.writer(f)
                for r in range(30): w.writerow([self.tbl.item(r, c).text() if self.tbl.item(r, c) else "" for c in range(12)])

    def load(self):
        p, _ = QFileDialog.getOpenFileName(self, "Open Sheet", f"{HOME}/Documents", "CSV (*.csv)")
        if p:
            for r, row in enumerate(csv.reader(open(p))):
                for c, val in enumerate(row[:12]): self.tbl.setItem(r, c, QTableWidgetItem(val))

app = QApplication(sys.argv); w = ZocoExcel() if len(sys.argv)>1 and sys.argv[1]=="excel" else ZocoWord(); w.show(); sys.exit(app.exec())
