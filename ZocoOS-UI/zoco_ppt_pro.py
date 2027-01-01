from zoco_ai_panel import ZocoAIPanel
import sys, os, json
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTextEdit, QListWidget,
                             QListWidgetItem, QFileDialog, QTabWidget, QLabel, QFrame, QLineEdit, QCheckBox, QSlider)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QKeySequence, QShortcut

HOME = os.path.expanduser("~/ZocoOS-Home")
QSS = """
QWidget { background: #e6e6e6; color: #262626; font-family: Sans; }
QWidget#TopBar { background: #b7472a; }
QTabWidget::pane { background: #f3f2f1; border: none; border-bottom: 1px solid #d1d1d1; }
QTabBar { background: #b7472a; }
QTabBar::tab { background: #b7472a; color: #ffffff; padding: 6px 15px; font-size: 12px; }
QTabBar::tab:selected { background: #f3f2f1; color: #b7472a; font-weight: bold; }
QFrame#Grp { background: #f3f2f1; border-right: 1px solid #d2d0ce; padding: 0 7px; }
QPushButton { background: transparent; color: #262626; border: 1px solid transparent; border-radius: 3px; padding: 4px 8px; font-size: 11px; font-weight: bold; }
QPushButton:hover { background: #e1dfdd; border: 1px solid #c8c6c4; }
QListWidget { background: #f3f2f1; border-right: 1px solid #d2d0ce; padding: 8px; }
QListWidget::item { background: #ffffff; color: #111827; border: 2px solid #cbd5e1; border-radius: 4px; margin: 5px 2px; padding: 14px 8px; font-weight: bold; }
QListWidget::item:selected { border: 2px solid #d83b01; background: #fff8f6; }
QLabel { background: transparent; }
"""
TEMPLATES = {
    "Teal Geometric (Default)": [
        {"title": "ZocoOS Presentation", "body": "Modern Geometric Deck  •  Click to Edit", "notes": "Welcome everyone.", "bg": "qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #ffffff,stop:0.72 #ffffff,stop:0.73 #4895a8,stop:1 #1e6074)", "fg": "#0f172a"},
        {"title": "Key Highlights", "body": "• Clean modular architecture\n• Fast native PyQt6 interface\n• Built-in office productivity", "notes": "Highlight speed.", "bg": "qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #ffffff,stop:0.78 #ffffff,stop:0.79 #5ba4b5,stop:1 #257085)", "fg": "#0f172a"}],
    "Business Pitch Deck": [
        {"title": "Company Vision 2026", "body": "Transforming Workflows with Next-Gen Software", "notes": "Opening hook.", "bg": "qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #0f172a,stop:1 #1e3a8a)", "fg": "#ffffff"},
        {"title": "Market Opportunity & Growth", "body": "• 3.5x Year-over-Year adoption\n• Enterprise-grade security\n• Global cloud expansion", "notes": "Show growth metrics.", "bg": "#ffffff", "fg": "#1e293b"}],
    "Tech & AI Keynote": [
        {"title": "Next-Gen AI Systems", "body": "Autonomous Agents & Local Edge Computing", "notes": "Keynote intro.", "bg": "qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #090d16,stop:1 #311042)", "fg": "#38bdf8"},
        {"title": "System Architecture", "body": "• Neural inference engine\n• Zero-latency local execution\n• Modular plugin ecosystem", "notes": "Walk through stack.", "bg": "#0f172a", "fg": "#e2e8f0"}],
    "Academic & Project Report": [
        {"title": "Project Research & Analysis", "body": "Department of Computer Science  •  2026", "notes": "Title slide.", "bg": "#f8fafc", "fg": "#0f172a"},
        {"title": "Methodology & Findings", "body": "1. Problem Definition\n2. Experimental Setup\n3. Performance Benchmarks & Conclusion", "notes": "Explain results.", "bg": "#ffffff", "fg": "#1e293b"}],
    "Coral Executive": [
        {"title": "Quarterly Strategy Review", "body": "Q4 Performance & Roadmap", "notes": "Executive summary.", "bg": "qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #7c2d12,stop:1 #b7472a)", "fg": "#ffffff"},
        {"title": "Action Plan", "body": "• Streamline delivery pipeline\n• Expand customer onboarding\n• Launch v2.0 milestone", "notes": "Next steps.", "bg": "#fff7ed", "fg": "#431407"}]
}

def make_group(parent_lay, title):
    box = QFrame(); box.setObjectName("Grp"); vl = QVBoxLayout(box); vl.setContentsMargins(4, 3, 6, 2); vl.setSpacing(2)
    body = QHBoxLayout(); body.setSpacing(5); vl.addLayout(body)
    lbl = QLabel(title); lbl.setAlignment(Qt.AlignmentFlag.AlignCenter); lbl.setStyleSheet("color:#605e5c;font-size:10px;"); vl.addWidget(lbl)
    parent_lay.addWidget(box); return body
class ZocoPowerPoint(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowTitle("Zoco PowerPoint"); self.setWindowFlags(Qt.WindowType.FramelessWindowHint); self.setStyleSheet(QSS)
        self.slides = [dict(s) for s in TEMPLATES["Teal Geometric (Default)"]]; self.cur = 0
        lay = QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(0)
        top = QWidget(); top.setObjectName("TopBar"); qa = QHBoxLayout(top); qa.setContentsMargins(8, 4, 8, 2)
        for lbl, fn in [("💾", self.save), ("📂", self.load), ("▶ F5", self.start_show)]:
            b = QPushButton(lbl); b.setStyleSheet("color:white;font-size:12px;"); b.clicked.connect(fn); qa.addWidget(b)
        qa.addStretch(); self.doc_lbl = QLabel("Presentation1 - Zoco PowerPoint"); self.doc_lbl.setStyleSheet("color:white;font-size:12px;font-weight:bold;"); qa.addWidget(self.doc_lbl); qa.addStretch()
        for sym, fn in [("—", self.showMinimized), ("⬜", lambda: self.showNormal() if self.isMaximized() else self.showMaximized()), ("✕", self.close)]:
            b = QPushButton(sym); b.setStyleSheet("color:white;font-size:12px;"); b.clicked.connect(fn); qa.addWidget(b)
        lay.addWidget(top)

        rib = QTabWidget(); rib.setFixedHeight(124); lay.addWidget(rib)
        tabs = {k: QWidget() for k in ["Home", "Templates", "Slide Master", "Slideshow"]}
        for k, w in tabs.items(): w.setStyleSheet("background:#f3f2f1;"); rib.addTab(w, k)
        hl, tl, ml, sl = [QHBoxLayout(tabs[k]) for k in ["Home", "Templates", "Slide Master", "Slideshow"]]

        g_sl = make_group(hl, "Slides")
        for lbl, fn in [("➕ New Slide", self.add_slide), ("📋 Duplicate", self.dup_slide), ("🗑 Delete", self.del_slide)]:
            b = QPushButton(lbl); b.clicked.connect(fn); g_sl.addWidget(b)
        g_ly = make_group(hl, "Slide Layouts")
        for l_name in ["Title Slide", "Title && Content", "Section Header", "Blank"]:
            b = QPushButton(l_name); b.clicked.connect(lambda _, x=l_name: self.apply_layout(x)); g_ly.addWidget(b)
        hl.addStretch()

        g_tp = make_group(tl, "Ready-Made Presentation Templates")
        for tname in TEMPLATES:
            b = QPushButton(f"📑 {tname}"); b.setMinimumHeight(56); b.clicked.connect(lambda _, k=tname: self.load_template(k)); g_tp.addWidget(b)
        tl.addStretch()

        g_ms = make_group(ml, "Master Layout")
        self.chk_title = QCheckBox("Title"); self.chk_title.setChecked(True); self.chk_title.toggled.connect(self.stitle_vis); g_ms.addWidget(self.chk_title)
        self.chk_foot = QCheckBox("Footer"); self.chk_foot.setChecked(True); self.chk_foot.toggled.connect(lambda v: self.sfoot.setVisible(v)); g_ms.addWidget(self.chk_foot)
        g_bg = make_group(ml, "Background")
        for cname, bg, fg in [("Teal Geo", TEMPLATES["Teal Geometric (Default)"][0]["bg"], "#0f172a"), ("White", "#ffffff", "#111827"), ("Dark Navy", "#0f172a", "#f8fafc"), ("Coral", "#b7472a", "#ffffff")]:
            b = QPushButton(cname); b.clicked.connect(lambda _, b1=bg, f1=fg: self.set_theme(b1, f1)); g_bg.addWidget(b)
        ml.addStretch()

        g_sh = make_group(sl, "Start Slideshow")
        b_f5 = QPushButton("▶ From Beginning (F5)"); b_f5.clicked.connect(self.start_show); g_sh.addWidget(b_f5); sl.addStretch()

        mid = QHBoxLayout(); self.side = QListWidget(); self.side.setFixedWidth(220); self.side.currentRowChanged.connect(self.select_slide); mid.addWidget(self.side)
        work = QVBoxLayout(); work.setContentsMargins(30, 20, 30, 10)
        self.card = QFrame(); self.card.setFixedSize(860, 484); cl = QVBoxLayout(self.card); cl.setContentsMargins(48, 42, 48, 28)
        self.stitle = QLineEdit(); self.stitle.setStyleSheet("font-size:30px;font-weight:bold;border:none;background:transparent;"); self.stitle.textChanged.connect(self.sync_data); cl.addWidget(self.stitle)
        self.sbody = QTextEdit(); self.sbody.setStyleSheet("font-size:18px;border:none;background:transparent;"); self.sbody.textChanged.connect(self.sync_data); cl.addWidget(self.sbody)
        self.sfoot = QLabel("ZocoOS Presentation  •  Slide 1"); self.sfoot.setStyleSheet("font-size:11px;background:transparent;"); cl.addWidget(self.sfoot)
        work.addStretch(); work.addWidget(self.card, alignment=Qt.AlignmentFlag.AlignCenter); work.addStretch()
        self.notes = QLineEdit(); self.notes.setPlaceholderText("Click to add speaker notes..."); self.notes.setStyleSheet("background:white;border:1px solid #c8c6c4;padding:6px;border-radius:4px;"); self.notes.textChanged.connect(self.sync_data); work.addWidget(self.notes)
        mid.addLayout(work, 1); self.ai = ZocoAIPanel(self.ai_apply_ppt, '#b7472a', self, lambda: '\n'.join([f'Slide {i+1}: {s["title"]} - {s["body"]}' for i, s in enumerate(self.slides)]), 'ppt'); mid.addWidget(self.ai); lay.addLayout(mid, 1)

        sb_w = QWidget(); sb_w.setStyleSheet("background:#f3f2f1;border-top:1px solid #d2d0ce;"); sb = QHBoxLayout(sb_w); sb.setContentsMargins(10, 2, 10, 2)
        self.stat = QLabel("Slide 1 of 2"); sb.addWidget(self.stat); sb.addStretch()
        zm = QSlider(Qt.Orientation.Horizontal); zm.setRange(60, 130); zm.setValue(100); zm.setFixedWidth(120)
        zm.valueChanged.connect(lambda v: self.card.setFixedSize(int(860*v/100), int(484*v/100))); sb.addWidget(QLabel("Zoom:")); sb.addWidget(zm); lay.addWidget(sb_w)
        QShortcut(QKeySequence("F5"), self, self.start_show); self.refresh_list()

    def ai_apply_ppt(self, txt):
        clean = txt.replace("```", "").strip()
        blocks = [b.strip() for b in clean.split("SLIDE:") if b.strip()]
        if len(blocks) >= 1 and "SLIDE:" in clean:
            bg = self.slides[self.cur]["bg"] if self.slides else "#ffffff"
            fg = self.slides[self.cur]["fg"] if self.slides else "#111827"
            new_slides = []
            for b in blocks:
                lines = [l.strip() for l in b.splitlines() if l.strip()]
                title = lines[0] if lines else "Untitled Slide"
                body = "\n".join(lines[1:]) if len(lines) > 1 else ""
                new_slides.append({"title": title, "body": body, "bg": bg, "fg": fg, "notes": ""})
            if len(new_slides) > 1:
                self.slides = new_slides; self.cur = 0
            else:
                self.slides[self.cur]["title"] = new_slides[0]["title"]
                self.slides[self.cur]["body"] = new_slides[0]["body"]
            self.refresh_list()
        else:
            self.sbody.append(clean)

    def stitle_vis(self, v): self.stitle.setVisible(v)
    def load_template(self, k): self.slides = [dict(s) for s in TEMPLATES[k]]; self.cur = 0; self.refresh_list()
    def apply_layout(self, l):
        if l == "Title Slide": self.stitle.setAlignment(Qt.AlignmentFlag.AlignCenter); self.stitle.setVisible(True); self.sbody.setVisible(True)
        elif l == "Title && Content": self.stitle.setAlignment(Qt.AlignmentFlag.AlignLeft); self.stitle.setVisible(True); self.sbody.setVisible(True)
        elif l == "Section Header": self.stitle.setAlignment(Qt.AlignmentFlag.AlignCenter); self.stitle.setVisible(True); self.sbody.setVisible(False)
        elif l == "Blank": self.stitle.setVisible(False); self.sbody.setVisible(False)

    def refresh_list(self):
        self.side.blockSignals(True); self.side.clear()
        for i, s in enumerate(self.slides): self.side.addItem(f"  {i+1}   {s['title'][:20]}")
        self.side.setCurrentRow(self.cur); self.side.blockSignals(False); self.load_slide()

    def load_slide(self):
        s = self.slides[self.cur]; self.stitle.blockSignals(True); self.sbody.blockSignals(True); self.notes.blockSignals(True)
        self.card.setStyleSheet(f"background:{s['bg']};color:{s['fg']};border:1px solid #94a3b8;border-radius:4px;")
        self.stitle.setText(s["title"]); self.sbody.setPlainText(s["body"]); self.notes.setText(s.get("notes", ""))
        self.sfoot.setText(f"ZocoOS Presentation  •  Slide {self.cur+1}"); self.stat.setText(f"Slide {self.cur+1} of {len(self.slides)}")
        self.stitle.blockSignals(False); self.sbody.blockSignals(False); self.notes.blockSignals(False)

    def sync_data(self):
        self.slides[self.cur].update({"title": self.stitle.text(), "body": self.sbody.toPlainText(), "notes": self.notes.text()})
        self.side.item(self.cur).setText(f"  {self.cur+1}   {self.stitle.text()[:20]}")

    def select_slide(self, r):
        if 0 <= r < len(self.slides): self.cur = r; self.load_slide()
    def add_slide(self):
        self.slides.append({"title": f"Slide {len(self.slides)+1} Title", "body": "• Key Point 1\n• Key Point 2", "notes": "", "bg": self.slides[self.cur]["bg"], "fg": self.slides[self.cur]["fg"]})
        self.cur = len(self.slides)-1; self.refresh_list()
    def dup_slide(self): self.slides.insert(self.cur+1, dict(self.slides[self.cur])); self.cur += 1; self.refresh_list()
    def del_slide(self):
        if len(self.slides) > 1: self.slides.pop(self.cur); self.cur = max(0, self.cur-1); self.refresh_list()
    def set_theme(self, bg, fg): self.slides[self.cur]["bg"], self.slides[self.cur]["fg"] = bg, fg; self.load_slide()

    def start_show(self):
        self.show_idx = 0; self.ov = QWidget(); self.ov.setWindowFlags(Qt.WindowType.FramelessWindowHint); self.ov.showFullScreen()
        ol = QVBoxLayout(self.ov); ol.setContentsMargins(90, 90, 90, 90)
        self.ot = QLabel(); self.ot.setStyleSheet("font-size:48px;font-weight:bold;"); ol.addWidget(self.ot)
        self.ob = QLabel(); self.ob.setStyleSheet("font-size:26px;"); self.ob.setWordWrap(True); ol.addWidget(self.ob); ol.addStretch()
        QShortcut(QKeySequence("Right"), self.ov, lambda: self.step_show(1)); QShortcut(QKeySequence("Left"), self.ov, lambda: self.step_show(-1))
        QShortcut(QKeySequence("Escape"), self.ov, self.ov.close); self.step_show(0)

    def step_show(self, d):
        self.show_idx = max(0, min(len(self.slides)-1, self.show_idx + d)); s = self.slides[self.show_idx]
        self.ov.setStyleSheet(f"background:{s['bg']};color:{s['fg']};"); self.ot.setText(s["title"]); self.ob.setText(s["body"])

    def save(self):
        p, _ = QFileDialog.getSaveFileName(self, "Save Deck", f"{HOME}/Documents/Presentation1.zppt", "Zoco Slides (*.zppt)")
        if p: json.dump(self.slides, open(p, "w"), indent=2); self.doc_lbl.setText(f"{os.path.basename(p)} - Zoco PowerPoint")
    def load(self):
        p, _ = QFileDialog.getOpenFileName(self, "Open Deck", f"{HOME}/Documents", "Zoco Slides (*.zppt)")
        if p: self.slides = json.load(open(p)); self.cur = 0; self.refresh_list(); self.doc_lbl.setText(f"{os.path.basename(p)} - Zoco PowerPoint")

app = QApplication(sys.argv); w = ZocoPowerPoint(); w.showMaximized(); sys.exit(app.exec())
