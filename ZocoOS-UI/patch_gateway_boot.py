p = "/opt/zoco-gateway/zoco_greeter.py"
c = open(p).read()
old_login = '''        subprocess.run(f'sudo sed -i "s|^autologin-user=.*|autologin-user={u}|" /etc/lightdm/lightdm.conf', shell=True)
        subprocess.Popen(["sudo", "systemctl", "restart", "lightdm"])'''
new_login = '''        subprocess.run(f'sudo sed -i "s|^autologin-user=.*|autologin-user={u}|; s|^user-session=.*|user-session=openbox|" /etc/lightdm/lightdm.conf', shell=True)
        subprocess.Popen(["sudo", "systemctl", "restart", "lightdm"])'''
open(p, "w").write(c.replace(old_login, new_login))

dp = "/home/sarvam/ZocoOS-UI/zoco_qt_desktop.py"
dc = open(dp).read()
dc = dc.replace('m.addAction("🚪  Exit ZocoOS UI", self.close)',
                'm.addAction("🔄  Switch User / Sign Out", lambda: subprocess.Popen(\'sudo sed -i "s|^autologin-user=.*|autologin-user=zoco-gate|; s|^user-session=.*|user-session=zoco-gateway|" /etc/lightdm/lightdm.conf && sudo systemctl restart lightdm\', shell=True))')
open(dp, "w").write(dc)
