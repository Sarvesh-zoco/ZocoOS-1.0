# ZocoOS GNU/Linux 1.0

**ZocoOS GNU/Linux 1.0** is a lightweight (~11 GB installed), distraction-free Linux distribution powered by the Linux kernel and designed from the ground up for students and developers.


### Desktop Showcase

![ZocoOS GNU/Linux 1.0 Desktop](screenshots/zocoos_desktop.png)

### Key Features
* **360° RGB Neural Identity Gateway (`zoco-gateway/`):** Custom LightDM greeter with circular user avatars, live RGB aura controls, custom wallpapers, and multi-user management.
* **Custom PyQt6 + Openbox Desktop Shell (`ZocoOS-UI/`):**
  * **Instant GNOME-Style Activities Overview (`zoco_overview.py`):** Triggered by the `Super` (Windows) key with live window thumbnails, instant app search, and dynamic workspaces (`WS 1`, `WS 2`, `＋`).
  * **3-Mode Interactive Screenshot Overlay (`zoco_screenshot_ui.py`):** Press `PrtSc` for `Selection`, `Screen`, or `Window` capture with automatic clipboard copy.
  * **Zoco Photos (`zoco_photos.py`):** Built-in gallery viewer with filmstrip thumbnails, zoom, rotation, and one-click wallpaper setting.
  * **Distraction-Free Zen Mode & Windows Productivity Shortcuts:** `Win + Left/Right/Up` Snap Layouts, `Ctrl + Shift + Esc` Task Manager, and `Win + V` Clipboard History.
* **Built-In Student Productivity Suite:**
  * **Zoco Office (`zoco_word_pro.py`, `zoco_excel_pro.py`, `zoco_ppt_pro.py`):** Native document, spreadsheet, and presentation editors.
  * **Zoco Teams (`zoco_teams_pro.py`) & ZocoOS AI (`zoco_ai_panel.py`):** Integrated collaboration workspace and AI assistant with offline templates plus optional Gemini / Ollama support.

### Quick Start & Default Credentials

1. **Clone & Install (No GitHub Password Required):**
   ```bash
   git clone https://github.com
   cd ZocoOS-1.0
   chmod +x install.sh && sudo ./install.sh
   ```
2. **System Login Password:** At the **360° RGB Neural Identity Gateway**, log in with **your own Linux user password** created on your machine.
3. **ZocoOS Lock Screen PIN (`🔒`):** Enter **`1234`** and press `Enter` to unlock the desktop overlay.

### Author
**Sarvesh Mahadevan** — Chennai, India


---

### Copyright & Licensing
**Copyright © 2027 Sarvesh Mahadevan. All Rights Reserved.**  
* **Personal & Educational Use (Free):** Anyone may download, install, and run this software free of charge for non-commercial personal or educational purposes.  
* **Commercial Use (Paid License):** Businesses, companies, and commercial organizations must obtain a **paid commercial license** from **Sarvesh Mahadevan** before using this software.  
* **Restrictions:** You may **not** fork, modify, redistribute, or sell this code or any derivative works.
