p = "/home/sarvam/ZocoOS-UI/zoco_settings_qt.py"
c = open(p).read()

# 1. Fix Sound & Display mnemonic underscore -> &&
c = c.replace('"Sound & Display"', '"Sound && Display"').replace('tab == "Sound & Display"', 'tab in ("Sound & Display", "Sound && Display")')

# 2. Keep ON/OFF & Connect pills compact (fixed width 105px instead of stretching half the card)
c = c.replace('b.setObjectName("PillOn" if st[0] else "PillOff")', 'b.setObjectName("PillOn" if st[0] else "PillOff"); b.setFixedWidth(105)')
c = c.replace('btn.setObjectName("PillOn" if act=="yes" else "Action")', 'btn.setObjectName("PillOn" if act=="yes" else "Action"); btn.setFixedWidth(105)')

# 3. Deduplicate dual-band Wi-Fi SSIDs (keep strongest/connected entry per SSID)
c = c.replace('for l in subprocess.getoutput("nmcli -t -f ACTIVE,SSID,SIGNAL dev wifi list").splitlines()[:5]:',
              'seen=set()\n            for l in subprocess.getoutput("nmcli -t -f ACTIVE,SSID,SIGNAL dev wifi list").splitlines():')
c = c.replace('if not ssid: continue', 'if not ssid or ssid in seen or len(seen)>=5: continue\n                seen.add(ssid)')

open(p, "w").write(c)
print("Fixed Sound && Display label, compact pill width & duplicate SSIDs!")
