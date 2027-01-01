from zoco_ai_panel import ZocoAIPanel
import sys, os, time
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTextEdit,
                             QFileDialog, QFontComboBox, QSpinBox, QColorDialog, QScrollArea, QTabWidget, QLabel, QInputDialog, QSlider, QFrame, QGraphicsDropShadowEffect)
from PyQt6.QtGui import QFont, QColor, QTextListFormat, QTextCharFormat, QTextBlockFormat
from PyQt6.QtCore import Qt
from PyQt6.QtPrintSupport import QPrinter

HOME = os.path.expanduser("~/ZocoOS-Home")
QSS = """
QWidget { background: #e6e6e6; color: #262626; font-family: Sans; }
QWidget#TopBar { background: #2b579a; }
QTabWidget::pane { background: #f3f2f1; border: none; border-bottom: 1px solid #d1d1d1; }
QTabBar { background: #2b579a; }
QTabBar::tab { background: #2b579a; color: #ffffff; padding: 6px 16px; font-size: 12px; }
QTabBar::tab:selected { background: #f3f2f1; color: #2b579a; font-weight: bold; }
QFrame#Grp { background: #f3f2f1; border-right: 1px solid #d2d0ce; padding: 0 6px; }
QPushButton { background: transparent; color: #262626; border: 1px solid transparent; border-radius: 3px; padding: 3px 6px; font-size: 11px; }
QPushButton:hover { background: #e1dfdd; border: 1px solid #c8c6c4; }
QPushButton:checked { background: #c7e0f4; border: 1px solid #2b579a; color: #004578; font-weight: bold; }
QPushButton#StyCard { background: #ffffff; border: 1px solid #d2d0ce; padding: 4px 10px; }
QPushButton#StyCard:hover { border: 1px solid #2b579a; }
QTextEdit#Page { background: #ffffff; color: #000000; border: 1px solid #8c8c8c; padding: 56px 68px; font-size: 12pt; }
QLabel { background: transparent; }
"""
def make_group(parent_lay, title):
    box = QFrame(); box.setObjectName("Grp"); vl = QVBoxLayout(box); vl.setContentsMargins(4, 3, 6, 2); vl.setSpacing(2)
    body = QHBoxLayout(); body.setSpacing(4); vl.addLayout(body)
    lbl = QLabel(title); lbl.setAlignment(Qt.AlignmentFlag.AlignCenter); lbl.setStyleSheet("color:#605e5c;font-size:10px;"); vl.addWidget(lbl)
    parent_lay.addWidget(box); return body

class ZocoWordPro(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowTitle("Zoco Word"); self.setWindowFlags(Qt.WindowType.FramelessWindowHint); self.resize(1220, 840); self.setStyleSheet(QSS); self.fp = ""; self.pg_bg = "#ffffff"
        lay = QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(0)
        top = QWidget(); top.setObjectName("TopBar"); qa = QHBoxLayout(top); qa.setContentsMargins(8, 4, 8, 2)
        for lbl, fn in [("💾", self.save), ("↩", lambda: self.ed.undo()), ("↪", lambda: self.ed.redo()), ("📂", self.load), ("🖨", self.pdf)]:
            b = QPushButton(lbl); b.setStyleSheet("color:white;font-size:13px;"); b.clicked.connect(fn); qa.addWidget(b)
        qa.addStretch(); self.doc_lbl = QLabel("Document1 - Word"); self.doc_lbl.setStyleSheet("color:white;font-size:12px;font-weight:bold;"); qa.addWidget(self.doc_lbl); qa.addStretch()
        mb = QPushButton("—"); mb.setStyleSheet("color:white;font-size:12px;"); mb.clicked.connect(self.showMinimized); qa.addWidget(mb)
        mx = QPushButton("⬜"); mx.setStyleSheet("color:white;font-size:12px;"); mx.clicked.connect(lambda: self.showNormal() if self.isMaximized() else self.showMaximized()); qa.addWidget(mx)
        xb = QPushButton("✕"); xb.setStyleSheet("color:white;font-size:12px;"); xb.clicked.connect(self.close); qa.addWidget(xb)
        lay.addWidget(top)

        rib = QTabWidget(); rib.setFixedHeight(138); lay.addWidget(rib)
        tabs = {k: QWidget() for k in ["File", "Home", "Insert", "Design", "Layout", "Review"]}
        for k, w in tabs.items(): w.setStyleSheet("background:#f3f2f1;"); rib.addTab(w, k)
        rib.setCurrentIndex(1)
        fl, hl, il, dl, ll, rl = [QHBoxLayout(tabs[k]) for k in ["File", "Home", "Insert", "Design", "Layout", "Review"]]

        g_clip = make_group(hl, "Clipboard")
        paste_b = QPushButton("📋\nPaste"); paste_b.setMinimumHeight(62); paste_b.clicked.connect(lambda: self.ed.paste()); g_clip.addWidget(paste_b)
        c_col = QVBoxLayout(); g_clip.addLayout(c_col)
        for lbl, fn in [("✂ Cut", lambda: self.ed.cut()), ("📄 Copy", lambda: self.ed.copy()), ("🖌 Format", lambda: self.ed.setCurrentCharFormat(QTextCharFormat()))]:
            b = QPushButton(lbl); b.clicked.connect(fn); c_col.addWidget(b)

        g_font = make_group(hl, "Font"); f_col = QVBoxLayout(); g_font.addLayout(f_col); r_f1, r_f2 = QHBoxLayout(), QHBoxLayout(); f_col.addLayout(r_f1); f_col.addLayout(r_f2)
        self.ff = QFontComboBox(); self.ff.setFixedWidth(155); self.ff.setStyleSheet("background:white;border:1px solid #c8c6c4;padding:2px;"); self.ff.currentFontChanged.connect(lambda f: self.merge_fmt(font=f.family())); r_f1.addWidget(self.ff)
        self.sz = QSpinBox(); self.sz.setRange(6, 96); self.sz.setValue(11); self.sz.setStyleSheet("background:white;border:1px solid #c8c6c4;padding:2px;"); self.sz.valueChanged.connect(lambda v: self.merge_fmt(size=v)); r_f1.addWidget(self.sz)
        for lbl, d in [("A▲", 2), ("A▼", -2), ("Aa", 0)]:
            b = QPushButton(lbl); b.clicked.connect(lambda _, x=d: self.sz.setValue(self.sz.value()+x) if x else self.cycle_case()); r_f1.addWidget(b)
        self.b_btn, self.i_btn, self.u_btn, self.s_btn = QPushButton("B"), QPushButton("I"), QPushButton("U"), QPushButton("ab")
        for btn, attr in [(self.b_btn, "bold"), (self.i_btn, "italic"), (self.u_btn, "under"), (self.s_btn, "strike")]:
            btn.setCheckable(True); btn.setFixedWidth(26); btn.clicked.connect(lambda _, a=attr: self.toggle_fmt(a)); r_f2.addWidget(btn)
        for lbl, fn in [("X₂", lambda: self.set_script(2)), ("X²", lambda: self.set_script(1)), ("🖍", self.pick_bg), ("A▾", self.pick_fg)]:
            b = QPushButton(lbl); b.clicked.connect(fn); r_f2.addWidget(b)

        g_para = make_group(hl, "Paragraph"); p_col = QVBoxLayout(); g_para.addLayout(p_col); r_p1, r_p2 = QHBoxLayout(), QHBoxLayout(); p_col.addLayout(r_p1); p_col.addLayout(r_p2)
        for lbl, fn in [("•≡", lambda: self.ed.textCursor().createList(QTextListFormat.Style.ListDisc)), ("1≡", lambda: self.ed.textCursor().createList(QTextListFormat.Style.ListDecimal)), ("↕", lambda: self.set_spacing(150))]:
            b = QPushButton(lbl); b.clicked.connect(fn); r_p1.addWidget(b)
        for lbl, fn in [("≡", lambda: self.ed.setAlignment(Qt.AlignmentFlag.AlignLeft)), ("≣", lambda: self.ed.setAlignment(Qt.AlignmentFlag.AlignCenter)), ("≢", lambda: self.ed.setAlignment(Qt.AlignmentFlag.AlignRight)), ("☰", lambda: self.ed.setAlignment(Qt.AlignmentFlag.AlignJustify))]:
            b = QPushButton(lbl); b.clicked.connect(fn); r_p2.addWidget(b)

        g_sty = make_group(hl, "Styles")
        for st, sub in [("AaBbCcDc\n¶ Normal", "Normal"), ("AaBbCcDc\n¶ No Spac...", "No Spacing"), ("AaBbCc\nHeading 1", "Heading 1"), ("AaBbCc\nHeading 2", "Heading 2"), ("AaBb\nTitle", "Title")]:
            b = QPushButton(st); b.setObjectName("StyCard"); b.setMinimumHeight(62); b.clicked.connect(lambda _, x=sub: self.apply_style(x)); g_sty.addWidget(b)

        g_ed = make_group(hl, "Editing"); e_col = QVBoxLayout(); g_ed.addLayout(e_col)
        for lbl, fn in [("🔍 Find", self.find_rep), ("⇄ Replace", self.find_rep), ("↖ Select All", lambda: self.ed.selectAll())]:
            b = QPushButton(lbl); b.clicked.connect(fn); e_col.addWidget(b)
        hl.addStretch()

        for lbl, fn in [("📄 New", self.new_doc), ("📂 Open", self.load), ("💾 Save", self.save), ("🖨 Export PDF", self.pdf)]:
            b = QPushButton(lbl); b.clicked.connect(fn); fl.addWidget(b)
        fl.addStretch()
        for lbl, fn in [("⊞ Table", self.ins_tbl), ("🖼 Picture", self.ins_img), ("— Page Break", lambda: self.ed.insertHtml("<hr><br>")), ("🔗 Link", self.ins_link), ("📅 Date & Time", lambda: self.ed.insertPlainText(time.strftime("%B %d, %Y")))]:
            b = QPushButton(lbl); b.clicked.connect(fn); il.addWidget(b)
        il.addStretch()
        for lbl, fn in [("🎨 Page Color", self.pick_page), ("Quote Style", lambda: self.apply_style("Quote"))]:
            b = QPushButton(lbl); b.clicked.connect(fn); dl.addWidget(b)
        dl.addStretch()
        for lbl, fn in [("📏 Narrow Margins", lambda: self.set_margins(30, 38)), ("📏 Normal Margins", lambda: self.set_margins(56, 68)), ("↕ Single", lambda: self.set_spacing(100)), ("↕ 1.5x", lambda: self.set_spacing(150))]:
            b = QPushButton(lbl); b.clicked.connect(fn); ll.addWidget(b)
        ll.addStretch()
        for lbl, fn in [("📊 Word Count", self.show_wc), ("🔍 Find & Replace", self.find_rep)]:
            b = QPushButton(lbl); b.clicked.connect(fn); rl.addWidget(b)
        rl.addStretch()
        hruler = QLabel("      |····1····|····2····|····3····|····4····|····5····|····6····|····7····|"); hruler.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hruler.setStyleSheet("background:#f3f2f1;color:#605e5c;font-family:Monospace;font-size:11px;border-bottom:1px solid #d2d0ce;padding:2px;"); lay.addWidget(hruler)

        mid = QHBoxLayout(); mid.setContentsMargins(0, 14, 0, 0)
        vruler = QLabel("1\n·\n·\n2\n·\n·\n3\n·\n·\n4\n·\n·\n5\n·\n·\n6"); vruler.setFixedWidth(22); vruler.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        vruler.setStyleSheet("background:#f3f2f1;color:#605e5c;font-family:Monospace;font-size:10px;border-right:1px solid #d2d0ce;padding-top:20px;"); mid.addWidget(vruler)
        sc = QScrollArea(); sc.setWidgetResizable(True); sc.setStyleSheet("QScrollArea{background:#ebebeb;border:none;}")
        pg_box = QWidget(); pg_box.setStyleSheet("background:#ebebeb;"); pl = QHBoxLayout(pg_box); pl.setContentsMargins(0, 12, 0, 24)
        self.ed = QTextEdit(); self.ed.setObjectName("Page"); self.ed.setStyleSheet("background:#ffffff;color:#000000;border:1px solid #cccccc;padding:48px 56px;font-size:12pt;"); self.ed.setFixedSize(572, 808); sh = QGraphicsDropShadowEffect(); sh.setBlurRadius(22); sh.setOffset(0, 4); sh.setColor(QColor(0, 0, 0, 95)); self.ed.setGraphicsEffect(sh)
        self.ed.textChanged.connect(self.upd_stat); self.ed.cursorPositionChanged.connect(self.sync_btns)
        pl.addStretch(); pl.addWidget(self.ed); pl.addStretch(); sc.setWidget(pg_box); mid.addWidget(sc, 1); self.ai = ZocoAIPanel(self.ai_apply_word, "#2b579a", self, lambda: (self.ed.textCursor().selectedText() or self.ed.toPlainText()), "word"); mid.addWidget(self.ai); lay.addLayout(mid, 1)

        sb_w = QWidget(); sb_w.setStyleSheet("background:#f3f2f1;border-top:1px solid #d2d0ce;"); sb = QHBoxLayout(sb_w); sb.setContentsMargins(10, 2, 10, 2)
        self.stat = QLabel("Page 1 of 1     0 words"); self.stat.setStyleSheet("color:#484644;font-size:11px;"); sb.addWidget(self.stat); sb.addStretch()
        self.zlbl = QLabel("72%"); self.zlbl.setStyleSheet("color:#484644;font-size:11px;"); zm = QSlider(Qt.Orientation.Horizontal); zm.setRange(60, 160); zm.setValue(72); zm.setFixedWidth(120)
        zm.valueChanged.connect(lambda v: (self.ed.setFixedSize(int(794*v/100), int(1123*v/100)), self.zlbl.setText(f"{v}%"))); sb.addWidget(zm); sb.addWidget(self.zlbl); lay.addWidget(sb_w)

    def ai_apply_word(self, txt):
        cur = self.ed.textCursor()
        clean = txt.replace("```html", "").replace("```", "").strip()
        if cur.hasSelection():
            cur.insertHtml(clean) if "<" in clean else cur.insertText(clean)
        elif "<h1>" in clean.lower() or len(clean) > 350:
            self.ed.setHtml(clean) if "<" in clean else self.ed.setPlainText(clean)
        else:
            cur.insertHtml(clean) if "<" in clean else cur.insertPlainText(clean)

    def merge_fmt(self, font=None, size=None):
        fmt = QTextCharFormat()
        if font: fmt.setFontFamilies([font])
        if size: fmt.setFontPointSize(float(size))
        self.ed.mergeCurrentCharFormat(fmt); self.ed.setFocus()

    def toggle_fmt(self, attr):
        fmt = QTextCharFormat()
        if attr == "bold": fmt.setFontWeight(QFont.Weight.Bold if self.b_btn.isChecked() else QFont.Weight.Normal)
        elif attr == "italic": fmt.setFontItalic(self.i_btn.isChecked())
        elif attr == "under": fmt.setFontUnderline(self.u_btn.isChecked())
        elif attr == "strike": fmt.setFontStrikeOut(self.s_btn.isChecked())
        self.ed.mergeCurrentCharFormat(fmt); self.ed.setFocus()

    def set_script(self, va):
        fmt = QTextCharFormat(); cur = self.ed.currentCharFormat().verticalAlignment()
        fmt.setVerticalAlignment(QTextCharFormat.VerticalAlignment.AlignNormal if cur.value == va else QTextCharFormat.VerticalAlignment(va))
        self.ed.mergeCurrentCharFormat(fmt)

    def cycle_case(self):
        cur = self.ed.textCursor(); txt = cur.selectedText()
        if txt: cur.insertText(txt.upper() if not txt.isupper() else (txt.lower() if not txt.islower() else txt.title()))

    def sync_btns(self):
        f = self.ed.currentCharFormat()
        self.b_btn.setChecked(f.fontWeight() == QFont.Weight.Bold); self.i_btn.setChecked(f.fontItalic())
        self.u_btn.setChecked(f.fontUnderline()); self.s_btn.setChecked(f.fontStrikeOut())

    def apply_style(self, st):
        mp = {"Normal": (11, False, False), "No Spacing": (11, False, False), "Title": (28, True, False), "Heading 1": (18, True, False), "Heading 2": (14, True, False), "Quote": (11, False, True)}
        sz, bd, it = mp.get(st, (11, False, False)); fmt = QTextCharFormat(); fmt.setFontPointSize(sz)
        fmt.setFontWeight(QFont.Weight.Bold if bd else QFont.Weight.Normal); fmt.setFontItalic(it); self.ed.mergeCurrentCharFormat(fmt)

    def set_spacing(self, pct): bf = QTextBlockFormat(); bf.setLineHeight(pct, 1); self.ed.textCursor().mergeBlockFormat(bf)
    def set_margins(self, v, h): self.ed.setStyleSheet(f"QTextEdit#Page {{ background: {self.pg_bg}; color: #000000; border: 1px solid #8c8c8c; padding: {v}px {h}px; font-size: 12pt; }}")
    def pick_page(self): c = QColorDialog.getColor(); (setattr(self, "pg_bg", c.name()), self.set_margins(56, 68)) if c.isValid() else None
    def show_wc(self): t = self.ed.toPlainText(); QInputDialog.getText(self, "Word Count", f"Words: {len(t.split())} | Characters: {len(t)}")
    def pick_fg(self): c = QColorDialog.getColor(); self.ed.setTextColor(c) if c.isValid() else None
    def pick_bg(self): c = QColorDialog.getColor(); self.ed.setTextBackgroundColor(c) if c.isValid() else None
    def ins_tbl(self):
        r, ok1 = QInputDialog.getInt(self, "Table", "Rows:", 3, 1, 30); c, ok2 = QInputDialog.getInt(self, "Table", "Columns:", 3, 1, 12)
        if ok1 and ok2: self.ed.textCursor().insertTable(r, c)
    def ins_img(self):
        p, _ = QFileDialog.getOpenFileName(self, "Insert Image", f"{HOME}/Pictures", "Images (*.png *.jpg *.jpeg)")
        if p: self.ed.textCursor().insertImage(p)
    def ins_link(self):
        u, ok = QInputDialog.getText(self, "Insert Link", "URL:")
        if ok and u: self.ed.insertHtml(f"<a href='{u}'>{u}</a> ")
    def find_rep(self):
        f, ok = QInputDialog.getText(self, "Find", "Find word:")
        if ok and f:
            r, ok2 = QInputDialog.getText(self, "Replace", f"Replace '{f}' with:")
            if ok2: self.ed.setHtml(self.ed.toHtml().replace(f, r))
    def upd_stat(self):
        t = self.ed.toPlainText(); pg = max(1, (len(t)//2800)+1); self.stat.setText(f"Page {pg} of {pg}     {len(t.split())} words")
    def new_doc(self): self.fp = ""; self.ed.clear(); self.doc_lbl.setText("Document1 - Word")
    def save(self):
        if not self.fp: self.fp, _ = QFileDialog.getSaveFileName(self, "Save", f"{HOME}/Documents/Document1.html", "Zoco Doc (*.html *.txt)")
        if self.fp: open(self.fp, "w").write(self.ed.toHtml() if self.fp.endswith(".html") else self.ed.toPlainText()); self.doc_lbl.setText(f"{os.path.basename(self.fp)} - Word")
    def load(self):
        p, _ = QFileDialog.getOpenFileName(self, "Open", f"{HOME}/Documents", "Docs (*.html *.txt)")
        if p: self.fp = p; txt = open(p).read(); self.ed.setHtml(txt) if p.endswith(".html") else self.ed.setPlainText(txt); self.doc_lbl.setText(f"{os.path.basename(p)} - Word")
    def pdf(self):
        p, _ = QFileDialog.getSaveFileName(self, "Export PDF", f"{HOME}/Documents/Document1.pdf", "PDF (*.pdf)")
        if p: pr = QPrinter(); pr.setOutputFormat(QPrinter.OutputFormat.PdfFormat); pr.setOutputFileName(p); self.ed.document().print(pr)

app = QApplication(sys.argv); w = ZocoWordPro(); w.showMaximized(); sys.exit(app.exec())
