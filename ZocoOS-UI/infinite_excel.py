p = "/home/sarvam/ZocoOS-UI/zoco_excel_pro.py"
c = open(p).read()

c = c.replace('self.tbl = QTableWidget(50, 20); self.tbl.setHorizontalHeaderLabels([chr(65+i) for i in range(20)])',
              'self.tbl = QTableWidget(500, 26); self.tbl.setHorizontalHeaderLabels([chr(65+i) for i in range(26)])')
c = c.replace('for r in range(50): w.writerow([self.tbl.item(r, c).text() if self.tbl.item(r, c) else "" for c in range(20)])',
              'for r in range(self.tbl.rowCount()): w.writerow([self.tbl.item(r, c).text() if self.tbl.item(r, c) else "" for c in range(26)])')
c = c.replace('for c, val in enumerate(row[:20]):', 'if r >= self.tbl.rowCount(): self.tbl.setRowCount(r+50)\n                for c, val in enumerate(row[:26]):')
c = c.replace('self.tbl.cellChanged.connect(self.on_edit);',
              'self.tbl.cellChanged.connect(self.on_edit); self.tbl.verticalScrollBar().valueChanged.connect(lambda v: self.tbl.setRowCount(self.tbl.rowCount()+200) if v > self.tbl.verticalScrollBar().maximum()-15 else None);')

open(p, "w").write(c)
print("Upgraded Zoco Excel to full A–Z columns & auto-expanding infinite rows!")
