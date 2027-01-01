# Changelog — ZocoOS GNU/Linux 1.0

## v1.0.1 (Latest Polish Release)
- **Zoco Paint (`zoco_paint.py`) & Zoco Photos (`zoco_photos.py`):** Added native canvas editor with `Ctrl + V` screenshot paste, drawing tools, custom `256x256` app icons, and gallery viewer.
- **Clipboard-First 3-Mode Screenshot Overlay (`zoco_screenshot_ui.py`):** `PrtSc` captures `Selection`, `Screen`, or `Window` directly to the X11 clipboard without cluttering disk storage.
- **Upgraded 3-Column Zoco Files Pro & Dark File Picker (`zoco_file_dialog.py`):** Added live preview pane, quick `Downloads`/`Wallpapers` jumps, and dark-glass filtered file dialogs.
- **Desktop & Top Bar Ergonomics:** Locked `Fri Jan 01` clock pill dead-center, added `'✕'` close buttons on extra Sticky Notes, enabled `OutExpo` Activities Overview with tab close buttons, and maximized windows by default.
- **ThinkPad ClickPad & Window Drag Ergonomics:** Configured `libinput` `clickfinger` mode (`xorg/40-libinput-thinkpad.conf`), disabled accidental middle-click paste, and added `Win/Alt + Left-Drag` window movement.

## v1.0.0 (Initial Release)
- Custom PyQt6 + Openbox desktop shell, 360° RGB Neural Identity Gateway (`zoco-gateway`), Zoco Word/Excel/PPT, Zoco Teams, and ZocoOS AI Commerce Assistant.
