import os
BASE = os.path.expanduser("~/ZocoOS-UI")

p = f"{BASE}/zoco_word_pro.py"; c = "from zoco_ai_panel import ZocoAIPanel\n" + open(p).read()
c = c.replace("mid.addStretch(); lay.addLayout(mid, 1)", "mid.addStretch(); self.ai = ZocoAIPanel(lambda t: self.ed.insertPlainText(t + '\\n'), '#2b579a'); mid.addWidget(self.ai); lay.addLayout(mid, 1)")
open(p, "w").write(c)

p = f"{BASE}/zoco_excel_pro.py"; c = "from zoco_ai_panel import ZocoAIPanel\n" + open(p).read()
c = c.replace("lay.addWidget(self.tbl, 1)", "bod = QHBoxLayout(); bod.addWidget(self.tbl, 1); self.ai = ZocoAIPanel(lambda t: self.tbl.setItem(max(0,self.tbl.currentRow()), max(0,self.tbl.currentColumn()), QTableWidgetItem(t)), '#217346'); bod.addWidget(self.cop if hasattr(self,'cop') else self.ai); lay.addLayout(bod, 1)")
open(p, "w").write(c)

p = f"{BASE}/zoco_ppt_pro.py"; c = "from zoco_ai_panel import ZocoAIPanel\n" + open(p).read()
c = c.replace("mid.addLayout(work, 1); lay.addLayout(mid, 1)", "mid.addLayout(work, 1); self.ai = ZocoAIPanel(lambda t: self.sbody.append(t), '#b7472a'); mid.addWidget(self.ai); lay.addLayout(mid, 1)")
open(p, "w").write(c)

mp = f"{BASE}/zoco_media_ai.py"; mc = open(mp).read()
mc = mc.replace("Zoco AI Assistant", "Zoco Commerce").replace("🧠  Zoco AI  •  System & Code Companion", "🛒  Zoco Commerce  •  Business, Inventory & Sales Hub")
open(mp, "w").write(mc)

dp = f"{BASE}/zoco_qt_desktop.py"; open(dp, "w").write(open(dp).read().replace("🧠 AI", "🛒 Commerce"))
print("Done! ✨ Zoco AI is now in Word, Excel & PowerPoint, and 🛒 Zoco Commerce is on your top bar.")
