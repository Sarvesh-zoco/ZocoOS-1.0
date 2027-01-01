p = "/home/sarvam/ZocoOS-UI/zoco_word_pro.py"
c = open(p).read()

c = c.replace('rib.setFixedHeight(112);', 'rib.setFixedHeight(148);')
c = c.replace('QWidget { background: #1e1e1e; color: #f3f4f6; font-family: Sans; }',
              'QWidget { background: #1e1e1e; color: #f3f4f6; font-family: Sans; } QLabel { background: transparent; }')
c = c.replace('b.setMinimumHeight(46);', 'b.setMinimumHeight(58);')
c = c.replace('self.ed.setFixedWidth(820)', 'self.ed.setFixedWidth(820); self.ed.setMinimumHeight(560)')

open(p, "w").write(c)
print("Fixed Ribbon clipping, top bar label background & full-height A4 page!")
