import sys, os, pty, fcntl, termios, struct, signal, select, re
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QPlainTextEdit, QMenu
from PyQt6.QtCore import Qt, QSocketNotifier
from PyQt6.QtGui import QFont, QTextCursor, QAction

ANSI_RE = re.compile(r'\x1b(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(?:\x07|\x1b\\))')

class ZocoTerminalWidget(QPlainTextEdit):
    def __init__(self):
        super().__init__()
        self.font_sz = 16
        self.setFont(QFont("Monospace", self.font_sz))
        self.setStyleSheet("""
            QPlainTextEdit {
                background-color: #ffffff;
                color: #0f172a;
                selection-background-color: #2563eb;
                selection-color: #ffffff;
                border: none;
                padding: 12px;
            }
        """)
        self.setUndoRedoEnabled(False)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)

        self.master_fd, slave_fd = pty.openpty()
        self.pid = os.fork()
        if self.pid == 0:
            os.close(self.master_fd)
            os.setsid()
            fcntl.ioctl(slave_fd, termios.TIOCSCTTY, 0)
            os.dup2(slave_fd, 0)
            os.dup2(slave_fd, 1)
            os.dup2(slave_fd, 2)
            os.close(slave_fd)
            env = os.environ.copy()
            env["TERM"] = "dumb"
            os.chdir(os.path.expanduser("~"))
            os.execvpe("/bin/bash", ["/bin/bash", "-i"], env)

        os.close(slave_fd)
        fl = fcntl.fcntl(self.master_fd, fcntl.F_GETFL)
        fcntl.fcntl(self.master_fd, fcntl.F_SETFL, fl | os.O_NONBLOCK)

        self.notifier = QSocketNotifier(self.master_fd, QSocketNotifier.Type.Read, self)
        self.notifier.activated.connect(self.read_pty)

    def read_pty(self):
        try:
            data = os.read(self.master_fd, 4096)
            if not data:
                QApplication.quit()
                return
            txt = ANSI_RE.sub("", data.decode("utf-8", errors="replace")).replace("\r", "")
            cur = self.textCursor()
            cur.movePosition(QTextCursor.MoveOperation.End)
            self.setTextCursor(cur)
            self.insertPlainText(txt)
            self.ensureCursorVisible()
        except OSError:
            pass

    def send_bytes(self, b):
        try:
            os.write(self.master_fd, b)
        except OSError:
            pass

    def keyPressEvent(self, e):
        mod = e.modifiers()
        key = e.key()
        if mod == (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier):
            if key == Qt.Key.Key_C:
                self.copy(); return
            if key == Qt.Key.Key_V:
                self.paste_clip(); return
        if mod == Qt.KeyboardModifier.ControlModifier and Qt.Key.Key_A <= key <= Qt.Key.Key_Z:
            self.send_bytes(bytes([key - Qt.Key.Key_A + 1])); return
        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.send_bytes(b"\r")
        elif key == Qt.Key.Key_Backspace:
            self.send_bytes(b"\x7f")
        elif key == Qt.Key.Key_Tab:
            self.send_bytes(b"\t")
        elif key == Qt.Key.Key_Up:
            self.send_bytes(b"\x1b[A")
        elif key == Qt.Key.Key_Down:
            self.send_bytes(b"\x1b[B")
        elif key == Qt.Key.Key_Right:
            self.send_bytes(b"\x1b[C")
        elif key == Qt.Key.Key_Left:
            self.send_bytes(b"\x1b[D")
        elif e.text():
            self.send_bytes(e.text().encode("utf-8"))

    def paste_clip(self):
        txt = QApplication.clipboard().text()
        if txt:
            self.send_bytes(txt.encode("utf-8"))

    def clear_term(self):
        self.clear()
        self.send_bytes(b"\r")

    def zoom(self, delta):
        self.font_sz = max(11, min(26, self.font_sz + delta))
        self.setFont(QFont("Monospace", self.font_sz))

    def contextMenuEvent(self, e):
        m = QMenu(self)
        m.setStyleSheet("""
            QMenu { background: #f8fafc; color: #0f172a; border: 1px solid #cbd5e1; border-radius: 10px; padding: 6px; font-size: 13px; font-weight: bold; }
            QMenu::item { padding: 8px 20px; border-radius: 6px; }
            QMenu::item:selected { background: #2563eb; color: #ffffff; }
        """)
        act_copy = QAction("📋  Copy          (Ctrl+Shift+C)", self)
        act_copy.setEnabled(self.textCursor().hasSelection())
        act_copy.triggered.connect(self.copy)

        act_paste = QAction("📥  Paste         (Ctrl+Shift+V)", self)
        act_paste.triggered.connect(self.paste_clip)

        act_sel = QAction("🔤  Select All", self)
        act_sel.triggered.connect(self.selectAll)

        act_clr = QAction("🧹  Clear Screen", self)
        act_clr.triggered.connect(self.clear_term)

        act_zin = QAction("🔍  Zoom In (+)", self)
        act_zin.triggered.connect(lambda: self.zoom(2))

        act_zout = QAction("🔎  Zoom Out (-)", self)
        act_zout.triggered.connect(lambda: self.zoom(-2))

        for a in (act_copy, act_paste, act_sel, act_clr, act_zin, act_zout):
            m.addAction(a)
        m.exec(e.globalPos())

    def closeEvent(self, e):
        try:
            os.kill(self.pid, signal.SIGHUP)
        except Exception:
            pass
        super().closeEvent(e)

class ZocoTerminalWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Terminal — sarvam@zocoos")
        self.resize(1120, 660)
        l = QVBoxLayout(self); l.setContentsMargins(0, 0, 0, 0)
        self.term = ZocoTerminalWidget()
        l.addWidget(self.term)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = ZocoTerminalWindow(); w.show(); w.term.setFocus()
    sys.exit(app.exec())
