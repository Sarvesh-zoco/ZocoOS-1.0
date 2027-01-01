from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt

def wrap_zoco_window(inner, title, accent="#18181b"):
    shell = QWidget(); shell.setWindowFlags(Qt.WindowType.FramelessWindowHint); shell.setStyleSheet("background:#0d0f14;")
    lay = QVBoxLayout(shell); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(0)
    bar = QWidget(); bar.setStyleSheet(f"background:{accent};border-bottom:1px solid #27272a;"); bl = QHBoxLayout(bar); bl.setContentsMargins(12, 5, 10, 5)
    t = QLabel(title); t.setStyleSheet("color:white;font-weight:bold;font-size:12px;background:transparent;"); bl.addWidget(t); bl.addStretch()
    for sym, fn in [("—", shell.showMinimized), ("⬜", lambda: shell.showNormal() if shell.isMaximized() else shell.showMaximized()), ("✕", shell.close)]:
        b = QPushButton(sym); b.setStyleSheet("color:white;background:transparent;border:none;font-size:12px;padding:2px 8px;"); b.clicked.connect(fn); bl.addWidget(b)
    lay.addWidget(bar); lay.addWidget(inner, 1); shell.showMaximized(); return shell
