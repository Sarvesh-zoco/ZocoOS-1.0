p = "/home/sarvam/ZocoOS-UI/zoco_word_pro.py"
c = open(p).read()

c = c.replace('self.ed.setFixedSize(794, 1123)', 'self.ed.setFixedSize(572, 808)')
c = c.replace('self.zlbl = QLabel("100%");', 'self.zlbl = QLabel("72%");')
c = c.replace('zm.setValue(100);', 'zm.setValue(72);')
c = c.replace('background:#e6e6e6;', 'background:#d4d4d4;')
c = c.replace('border: 1px solid #bfbfbf;', 'border: 1px solid #8c8c8c;')

open(p, "w").write(c)
print("Set default A4 page zoom to 72% (full A4 sheet visible at once)!")
