import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPixmap, QPainter, QColor, QFont, QLinearGradient, QPen, QPainterPath
from PyQt6.QtCore import Qt, QRect

app = QApplication(sys.argv); out_d = os.path.expanduser("~/ZocoOS-UI/icons"); os.makedirs(out_d, exist_ok=True)

def base_card(p, c1, c2):
    g = QLinearGradient(0, 0, 128, 128); g.setColorAt(0, QColor(c1)); g.setColorAt(1, QColor(c2))
    p.setBrush(g); p.setPen(QPen(QColor(255, 255, 255, 65), 2)); p.drawRoundedRect(10, 10, 108, 108, 26, 26)

def save_icon(name, draw_fn):
    pm = QPixmap(128, 128); pm.fill(Qt.GlobalColor.transparent); p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing)
    draw_fn(p); p.end(); pm.save(f"{out_d}/{name}.png")

def d_word(p):
    base_card(p, "#1e3a8a", "#2563eb"); p.setBrush(QColor("#ffffff")); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(38, 22, 64, 84, 8, 8)
    p.setPen(QPen(QColor("#93c5fd"), 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    for y in (42, 56, 70, 84): p.drawLine(50, y, 90, y)
    p.setBrush(QColor("#185abd")); p.setPen(QColor("#93c5fd")); p.drawRoundedRect(18, 40, 44, 48, 10, 10)
    p.setPen(QColor("white")); p.setFont(QFont("Sans", 22, QFont.Weight.Bold)); p.drawText(QRect(18, 40, 44, 48), Qt.AlignmentFlag.AlignCenter, "W")

def d_excel(p):
    base_card(p, "#064e3b", "#10b981")
    for r in range(3):
        for c in range(2):
            p.setBrush(QColor("#a7f3d0" if (r+c)%2==0 else "#6ee7b7")); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(46+c*28, 26+r*26, 24, 22, 4, 4)
    p.setBrush(QColor("#107c41")); p.setPen(QColor("#a7f3d0")); p.drawRoundedRect(18, 40, 44, 48, 10, 10)
    p.setPen(QColor("white")); p.setFont(QFont("Sans", 22, QFont.Weight.Bold)); p.drawText(QRect(18, 40, 44, 48), Qt.AlignmentFlag.AlignCenter, "X")

def d_ppt(p):
    base_card(p, "#7c2d12", "#f97316"); p.setBrush(QColor("#fed7aa")); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(38, 24, 66, 66)
    p.setBrush(QColor("#ea580c")); p.drawPie(38, 24, 66, 66, 0, 130*16)
    p.setBrush(QColor("#b7472a")); p.setPen(QColor("#fed7aa")); p.drawRoundedRect(18, 42, 44, 48, 10, 10)
    p.setPen(QColor("white")); p.setFont(QFont("Sans", 22, QFont.Weight.Bold)); p.drawText(QRect(18, 42, 44, 48), Qt.AlignmentFlag.AlignCenter, "P")

def d_ai(p):
    base_card(p, "#090d16", "#1e1b4b"); p.setPen(QPen(QColor("#38bdf8"), 3)); p.setBrush(Qt.BrushStyle.NoBrush); p.drawEllipse(26, 26, 76, 76)
    p.setPen(QPen(QColor("#a855f7"), 2)); p.drawEllipse(38, 38, 52, 52)
    star = QPainterPath(); star.moveTo(64, 34); star.quadTo(64, 64, 94, 64); star.quadTo(64, 64, 64, 94); star.quadTo(64, 64, 34, 64); star.quadTo(64, 64, 64, 34)
    p.setBrush(QColor("#38bdf8")); p.setPen(Qt.PenStyle.NoPen); p.drawPath(star)

def d_code(p):
    base_card(p, "#1e1b4b", "#4c1d95"); p.setBrush(QColor("#0f172a")); p.drawRoundedRect(22, 26, 84, 76, 10, 10)
    for i, col in enumerate(("#ef4444", "#f59e0b", "#10b981")): p.setBrush(QColor(col)); p.drawEllipse(30+i*11, 33, 6, 6)
    p.setPen(QColor("#38bdf8")); p.setFont(QFont("Monospace", 22, QFont.Weight.Bold)); p.drawText(QRect(22, 42, 84, 56), Qt.AlignmentFlag.AlignCenter, "</>")

def d_files(p):
    base_card(p, "#0369a1", "#38bdf8"); p.setBrush(QColor("#e0f2fe")); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(26, 32, 42, 22, 6, 6)
    p.setBrush(QColor("#ffffff")); p.drawRoundedRect(30, 40, 68, 46, 6, 6); p.setBrush(QColor("#0284c7")); p.drawRoundedRect(24, 48, 80, 48, 10, 10)

def d_task(p):
    base_card(p, "#111827", "#1f2937"); pulse = QPainterPath(); pulse.moveTo(22, 68); pulse.lineTo(44, 68); pulse.lineTo(54, 36); pulse.lineTo(68, 92); pulse.lineTo(80, 52); pulse.lineTo(90, 68); pulse.lineTo(106, 68)
    p.setPen(QPen(QColor("#34d399"), 5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)); p.drawPath(pulse)

def d_term(p):
    base_card(p, "#09090b", "#27272a"); p.setPen(QColor("#4ade80")); p.setFont(QFont("Monospace", 28, QFont.Weight.Bold)); p.drawText(QRect(18, 22, 92, 84), Qt.AlignmentFlag.AlignCenter, ">_")

for nm, fn in (("Zoco Word", d_word), ("Zoco Excel", d_excel), ("Zoco PowerPoint", d_ppt), ("ZocoOS AI", d_ai), ("Code Studio", d_code), ("Files", d_files), ("Task Mgr", d_task), ("Terminal", d_term)):
    save_icon(nm, fn)
print("All 8 layered product icons generated cleanly!")
