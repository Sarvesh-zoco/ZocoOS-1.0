p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

# 1. Add QCheckBox import
c = c.replace("QMenu, QSlider, QCalendarWidget, QFileDialog)",
              "QMenu, QSlider, QCalendarWidget, QFileDialog, QCheckBox)")

# 2. Add Widgets button to Top Bar
c = c.replace('cc_b = QPushButton("🎛 Control");',
              'wg_b = QPushButton("🧩 Widgets"); wg_b.setStyleSheet("background:#1a1f2c;color:#34d399;border:1px solid #10b981;border-radius:8px;padding:3px 8px;font-size:11px;font-weight:bold;"); wg_b.clicked.connect(lambda: (self.wg_pop.setVisible(not self.wg_pop.isVisible()), self.wg_pop.raise_()))\n        cc_b = QPushButton("🎛 Control");')
c = c.replace('bl.addWidget(self.ram); bl.addWidget(cc_b);',
              'bl.addWidget(self.ram); bl.addWidget(wg_b); bl.addWidget(cc_b);')

# 3. Build Split-Open Widgets Drawer & Extra Sticky Notes list
drawer_code = '''        self.extra_notes = []
        self.wg_pop = QFrame(self.cv); self.wg_pop.hide()
        self.wg_pop.setStyleSheet("QFrame{background:rgba(17,24,39,0.96);border:1px solid #10b981;border-radius:16px;padding:12px;}QCheckBox{color:#f8fafc;font-weight:bold;font-size:12px;spacing:8px;}")
        wgl = QVBoxLayout(self.wg_pop); wgl.setSpacing(8)
        whdr = QLabel("🧩 Desktop Widgets & Toggles"); whdr.setStyleSheet("color:#34d399;font-weight:bold;font-size:13px;border:none;"); wgl.addWidget(whdr)

        for idx in range(4):
            cb = QCheckBox(f"Show Workspace Tab WS {idx+1}"); cb.setChecked(True)
            cb.toggled.connect(lambda v, i=idx: self.ws_btns[i].setVisible(v))
            wgl.addWidget(cb)

        cb_note = QCheckBox("Show Main Sticky Note"); cb_note.setChecked(True)
        cb_note.toggled.connect(lambda v: self.note.setVisible(v)); wgl.addWidget(cb_note)

        add_nb = QPushButton("＋ Add Extra Sticky Note"); add_nb.setStyleSheet("background:#059669;color:white;padding:7px;border-radius:8px;font-weight:bold;")
        add_nb.clicked.connect(self.add_extra_note); wgl.addWidget(add_nb)

        cb_hud = QCheckBox("Show Weather & Battery Pill"); cb_hud.setChecked(True)
        cb_hud.toggled.connect(lambda v: self.hud.setVisible(v)); wgl.addWidget(cb_hud)

        cb_dock = QCheckBox("Show Bottom App Dock"); cb_dock.setChecked(True)
        cb_dock.toggled.connect(lambda v: self.bdock.setVisible(v)); wgl.addWidget(cb_dock)

        cb_tiles = QCheckBox("Show Desktop App Icons"); cb_tiles.setChecked(True)
        cb_tiles.toggled.connect(lambda v: [t.setVisible(v) for t in self.tiles]); wgl.addWidget(cb_tiles)

        self.upd_wx();'''

c = c.replace('        self.upd_wx();', drawer_code)

# 4. Position Widgets Drawer cleanly & add add_extra_note() method
c = c.replace('self.cc.setGeometry(w - 280, 44, 265, 335)',
              'self.wg_pop.setGeometry(w - 310, 44, 285, 360)\n        self.cc.setGeometry(w - 280, 44, 265, 335)')

extra_fn = '''    def add_extra_note(self):
        off = len(self.extra_notes) * 28
        n = DragNote(self.cv, [self.width() - 320 - off, 140 + off])
        n.ed.setPlainText("New Note...")
        n.show(); n.raise_()
        self.extra_notes.append(n)

    def toggle_zen(self):'''

c = c.replace('    def toggle_zen(self):', extra_fn)
open(p, "w").write(c)
