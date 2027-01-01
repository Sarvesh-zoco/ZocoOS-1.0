p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()

c = c.replace('QLineEdit, QInputDialog)', 'QLineEdit, QInputDialog, QProgressBar)')
pills = '''        ai_b = QPushButton("🧠 AI"); ai_b.setStyleSheet("background:#1e2330;color:#38bdf8;border-radius:10px;padding:3px 9px;font-weight:bold;font-size:11px;"); ai_b.clicked.connect(lambda: subprocess.Popen(["python3", f"{BASE}/zoco_media_ai.py", "ai"])); bl.addWidget(ai_b)
        med_b = QPushButton("🎵 Media"); med_b.setStyleSheet("background:#1e2330;color:#f472b6;border-radius:10px;padding:3px 9px;font-weight:bold;font-size:11px;"); med_b.clicked.connect(lambda: subprocess.Popen(["python3", f"{BASE}/zoco_media_ai.py", "media"])); bl.addWidget(med_b)
        self.ws = 1;'''
c = c.replace('        self.ws = 1;', pills)

splash = '''app = QApplication(sys.argv)
sp = QFrame(); sp.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint); sp.resize(440, 200)
sp.setStyleSheet("background:#0d0f14;border:2px solid #38bdf8;border-radius:20px;color:white;")
sl = QVBoxLayout(sp); sl.setAlignment(Qt.AlignmentFlag.AlignCenter)
t1 = QLabel("⚡ ZocoOS GNU/Linux 1.0"); t1.setStyleSheet("font-size:22px;font-weight:bold;color:#38bdf8;border:none;"); sl.addWidget(t1)
pb = QProgressBar(); pb.setRange(0, 100); pb.setValue(100); pb.setFixedWidth(300); pb.setStyleSheet("QProgressBar{background:#1e2330;border-radius:6px;height:10px;}QProgressBar::chunk{background:#38bdf8;border-radius:6px;}"); sl.addWidget(pb)
sp.show(); QTimer.singleShot(1100, sp.close)
w = ZocoDesktop(); w.showFullScreen(); sys.exit(app.exec())'''

c = c.replace('app = QApplication(sys.argv); w = ZocoDesktop(); w.showFullScreen(); sys.exit(app.exec())', splash)
open(p, "w").write(c)
print("Added ZocoOS Startup Splash, 🧠 AI & 🎵 Media!")
