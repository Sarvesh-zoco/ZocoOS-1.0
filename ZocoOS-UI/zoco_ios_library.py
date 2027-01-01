PROTECTED_APPS = {"Zoco Word", "Zoco Excel", "Zoco PowerPoint", "Zoco Teams", "ZocoOS AI", "Zoco Settings"}
import os, json, subprocess
from PyQt6.QtWidgets import (QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QLineEdit, QToolButton, QScrollArea, QWidget, QGridLayout, QMenu, QMessageBox)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon


CORE_ENTRIES = [
    {"name": "Zoco Word", "icon": "Zoco Word", "color": "#38bdf8", "cmd": "open_word", "gx": 1, "gy": 0},
    {"name": "Zoco Excel", "icon": "Zoco Excel", "color": "#34d399", "cmd": "open_excel", "gx": 1, "gy": 1},
    {"name": "Zoco PowerPoint", "icon": "Zoco PowerPoint", "color": "#f97316", "cmd": "open_ppt", "gx": 1, "gy": 2},
    {"name": "Zoco Teams", "icon": "Zoco Teams", "color": "#818cf8", "cmd": "open_teams", "gx": 2, "gy": 0},
    {"name": "ZocoOS AI", "icon": "ZocoOS AI", "color": "#c084fc", "cmd": "open_ai", "gx": 1, "gy": 3},
]

def ensure_protected_apps(apps_list):
    existing = {a["name"] for a in apps_list}
    changed = False
    for core in CORE_ENTRIES:
        if core["name"] not in existing:
            apps_list.append(dict(core))
            changed = True
    return changed

class IOSAppLibrary(QFrame):
    def __init__(self, parent, items_ref, get_icon_fn, run_cmd_fn, save_fn):
        super().__init__(parent)
        self.items_ref = items_ref
        self.get_icon = get_icon_fn
        self.run_cmd = run_cmd_fn
        self.save_fn = save_fn
        self.setStyleSheet("""
            QFrame#IOSLib { background: rgba(11, 15, 25, 0.94); border-right: 2px solid #38bdf8; border-top-right-radius: 24px; border-bottom-right-radius: 24px; }
            QLineEdit#LibSearch { background: rgba(30, 41, 59, 0.92); color: #f8fafc; border: 1px solid #38bdf8; border-radius: 16px; padding: 10px 14px; font-size: 13px; }
            QFrame#FolderCard { background: rgba(23, 31, 48, 0.85); border: 1px solid rgba(56, 189, 248, 0.35); border-radius: 22px; }
            QToolButton#Squircle { background: rgba(30, 41, 59, 0.88); border: 1px solid rgba(255, 255, 255, 0.12); border-radius: 20px; color: #f8fafc; font-size: 11px; font-weight: bold; padding: 6px; }
            QToolButton#Squircle:hover { background: rgba(37, 99, 235, 0.45); border: 1px solid #38bdf8; }
        """)
        self.setObjectName("IOSLib")

        root = QVBoxLayout(self); root.setContentsMargins(16, 16, 16, 16); root.setSpacing(12)

        hdr_row = QHBoxLayout()
        title = QLabel("📱 App Library"); title.setStyleSheet("color:#f8fafc;font-size:18px;font-weight:bold;background:transparent;")
        close_b = QPushButton("✕"); close_b.setFixedSize(30, 30)
        close_b.setStyleSheet("background:#1e293b;color:#94a3b8;border-radius:15px;font-weight:bold;border:none;")
        close_b.clicked.connect(self.hide)
        hdr_row.addWidget(title); hdr_row.addStretch(); hdr_row.addWidget(close_b)
        root.addLayout(hdr_row)

        self.search = QLineEdit(); self.search.setObjectName("LibSearch")
        self.search.setPlaceholderText("🔍 Search App Library...")
        self.search.textChanged.connect(self.rebuild)
        root.addWidget(self.search)

        sc = QScrollArea(); sc.setWidgetResizable(True)
        sc.setStyleSheet("QScrollArea{background:transparent;border:none;}QWidget{background:transparent;}")
        self.body = QWidget(); self.bl = QVBoxLayout(self.body); self.bl.setContentsMargins(0, 0, 4, 0); self.bl.setSpacing(14)
        sc.setWidget(self.body)
        root.addWidget(sc, 1)

        self.rebuild()

    def make_squircle(self, item, size=84, icon_px=40):
        b = QToolButton(); b.setObjectName("Squircle")
        b.setText(item["name"]); b.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        b.setIcon(self.get_icon(item["name"])); b.setIconSize(QSize(icon_px, icon_px))
        b.setFixedSize(size, size)
        b.clicked.connect(lambda _, c=item["cmd"]: (self.hide(), self.run_cmd(c)))
        b.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        b.customContextMenuRequested.connect(lambda pos, it=item, btn=b: self.app_ctx(btn.mapToGlobal(pos), it))
        return b

    def app_ctx(self, gpos, item):
        m = QMenu(self); m.setStyleSheet("QMenu{background:#0f172a;color:white;border:1px solid #38bdf8;border-radius:10px;padding:6px;font-weight:bold;}")
        m.addAction(f"▶ Open {item['name']}", lambda: (self.hide(), self.run_cmd(item["cmd"])))
        if item["name"] in PROTECTED_APPS:
            lock_act = m.addAction("🔒 Protected Core App (Cannot Delete)")
            lock_act.setEnabled(False)
        else:
            m.addAction("🗑 Remove App", lambda: self.remove_app(item))
        m.exec(gpos)

    def remove_app(self, item):
        if item["name"] in PROTECTED_APPS:
            QMessageBox.warning(self, "Protected Suite", f"{item['name']} is a permanent ZocoOS core application and cannot be deleted.")
            return
        self.items_ref[:] = [i for i in self.items_ref if i["name"] != item["name"]]
        self.save_fn(); self.rebuild()

    def rebuild(self):
        while self.bl.count():
            w = self.bl.takeAt(0).widget()
            if w: w.deleteLater()

        q = self.search.text().lower().strip()
        filtered = [i for i in self.items_ref if q in i["name"].lower()]

        if not q:
            # iOS Category Folder Cards
            cats = [
                ("✦ Zoco Office & AI (Protected)", [i for i in self.items_ref if i["name"] in PROTECTED_APPS]),
                ("⌘ Developer & System", [i for i in self.items_ref if i["name"] not in PROTECTED_APPS]),
            ]
            for cname, clist in cats:
                if not clist: continue
                card = QFrame(); card.setObjectName("FolderCard")
                cl = QVBoxLayout(card); cl.setContentsMargins(12, 10, 12, 12); cl.setSpacing(8)
                lbl = QLabel(cname); lbl.setStyleSheet("color:#38bdf8;font-size:12px;font-weight:bold;")
                cl.addWidget(lbl)
                grid = QGridLayout(); grid.setSpacing(10)
                for idx, it in enumerate(clist):
                    grid.addWidget(self.make_squircle(it, 98, 42), idx // 3, idx % 3)
                cl.addLayout(grid)
                self.bl.addWidget(card)

        # All Matching Apps Squircle Grid
        all_lbl = QLabel("All Applications" if not q else f"Search Results ({len(filtered)})")
        all_lbl.setStyleSheet("color:#94a3b8;font-size:12px;font-weight:bold;padding-left:4px;")
        self.bl.addWidget(all_lbl)

        agrid_w = QWidget(); agrid = QGridLayout(agrid_w); agrid.setSpacing(10); agrid.setContentsMargins(0, 0, 0, 0)
        for idx, it in enumerate(filtered):
            agrid.addWidget(self.make_squircle(it, 98, 42), idx // 3, idx % 3)
        self.bl.addWidget(agrid_w)
        self.bl.addStretch()
