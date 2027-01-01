p = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
c = open(p).read()
# Remove any mis-indented top block before 'from PyQt6'
idx = c.find("from PyQt6.QtWidgets")
if idx != -1:
    hdr = "import sys, os, json, time, subprocess, threading, urllib.request\nos.environ.setdefault('QT_QPA_PLATFORM', 'xcb')\n"
    c = hdr + c[idx:]
open(p, "w").write(c)
