#!/bin/bash
set -e
echo "Installing ZocoOS 1.0 Desktop Shell..."
mkdir -p "$HOME/ZocoOS-UI" "$HOME/.config/openbox" "$HOME/.config/xfce4/terminal"
cp -rf ZocoOS-UI/* "$HOME/ZocoOS-UI/"
cp -f openbox/rc.xml openbox/autostart "$HOME/.config/openbox/"
cp -f openbox/xbindkeysrc "$HOME/.xbindkeysrc" 2>/dev/null || true
cp -f terminal/terminalrc "$HOME/.config/xfce4/terminal/terminalrc" 2>/dev/null || true
sudo cp -f bin/zoco-* /usr/local/bin/ 2>/dev/null || true
sudo chmod +x /usr/local/bin/zoco-* 2>/dev/null || true
sudo mkdir -p /opt/zoco-gateway /etc/X11/xorg.conf.d
sudo cp -f zoco-gateway/*.py /opt/zoco-gateway/ 2>/dev/null || true
sudo cp -f xorg/40-libinput-thinkpad.conf /etc/X11/xorg.conf.d/ 2>/dev/null || true
echo "Done! Log into the Openbox / ZocoOS session to launch ZocoOS 1.0."
