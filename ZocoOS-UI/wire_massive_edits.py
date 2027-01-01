import os
UI = "/home/sarvam/ZocoOS-UI"

# 1. Zoco Word: Replace selection if highlighted, replace entire doc if full rewrite/H1, else insert at cursor
wp = f"{UI}/zoco_word_pro.py"
wc = open(wp).read()
word_handler = '''    def ai_apply_word(self, txt):
        cur = self.ed.textCursor()
        clean = txt.replace("```html", "").replace("```", "").strip()
        if cur.hasSelection():
            cur.insertHtml(clean) if "<" in clean else cur.insertText(clean)
        elif "<h1>" in clean.lower() or len(clean) > 350:
            self.ed.setHtml(clean) if "<" in clean else self.ed.setPlainText(clean)
        else:
            cur.insertHtml(clean) if "<" in clean else cur.insertPlainText(clean)

    def merge_fmt(self, font=None, size=None):'''
wc = wc.replace('self.ai = ZocoAIPanel(lambda t: self.ed.insertPlainText(t), "#2b579a")',
                'self.ai = ZocoAIPanel(self.ai_apply_word, "#2b579a", self, lambda: (self.ed.textCursor().selectedText() or self.ed.toPlainText()), "word")')
wc = wc.replace('    def merge_fmt(self, font=None, size=None):', word_handler)
open(wp, "w").write(wc)

# 2. Zoco Excel: Populate multi-row / multi-column ranges + formulas from pipe/CSV output
ep = f"{UI}/zoco_excel_pro.py"
ec = open(ep).read()
excel_handler = '''    def ai_apply_excel(self, txt):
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
        return "\\n".join(out)

    def on_sel(self, r, c, pr, pc):'''
ec = ec.replace("self.ai = ZocoAIPanel(lambda t: self.tbl.setItem(max(0,self.tbl.currentRow()), max(0,self.tbl.currentColumn()), QTableWidgetItem(t)), '#217346')",
                "self.ai = ZocoAIPanel(self.ai_apply_excel, '#217346', self, self.ai_excel_ctx, 'excel')")
ec = ec.replace('    def on_sel(self, r, c, pr, pc):', excel_handler)
open(ep, "w").write(ec)

# 3. Zoco PowerPoint: Build or update full multi-slide presentations from SLIDE: blocks
pp = f"{UI}/zoco_ppt_pro.py"
pc = open(pp).read()
ppt_handler = '''    def ai_apply_ppt(self, txt):
        clean = txt.replace("```", "").strip()
        blocks = [b.strip() for b in clean.split("SLIDE:") if b.strip()]
        if len(blocks) >= 1 and "SLIDE:" in clean:
            bg = self.slides[self.cur]["bg"] if self.slides else "#ffffff"
            fg = self.slides[self.cur]["fg"] if self.slides else "#111827"
            new_slides = []
            for b in blocks:
                lines = [l.strip() for l in b.splitlines() if l.strip()]
                title = lines[0] if lines else "Untitled Slide"
                body = "\\n".join(lines[1:]) if len(lines) > 1 else ""
                new_slides.append({"title": title, "body": body, "bg": bg, "fg": fg, "notes": ""})
            if len(new_slides) > 1:
                self.slides = new_slides; self.cur = 0
            else:
                self.slides[self.cur]["title"] = new_slides[0]["title"]
                self.slides[self.cur]["body"] = new_slides[0]["body"]
            self.refresh_list()
        else:
            self.sbody.append(clean)

    def stitle_vis(self, v):'''
pc = pc.replace("self.ai = ZocoAIPanel(lambda t: self.sbody.append(t), '#b7472a')",
                "self.ai = ZocoAIPanel(self.ai_apply_ppt, '#b7472a', self, lambda: '\\n'.join([f'Slide {i+1}: {s[\"title\"]} - {s[\"body\"]}' for i, s in enumerate(self.slides)]), 'ppt')")
pc = pc.replace('    def stitle_vis(self, v):', ppt_handler)
open(pp, "w").write(pc)
print("Wired autonomous multi-edit ZocoOS AI into Word, Excel & PowerPoint!")
