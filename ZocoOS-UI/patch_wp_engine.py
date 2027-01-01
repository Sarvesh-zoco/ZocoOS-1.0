code = open("/home/sarvam/ZocoOS-UI/zoco_desktop.py").read()

wp_engine = '''from PIL import Image, ImageTk
WP_CFG = os.path.expanduser("~/ZocoOS-UI/wallpaper.txt")
def apply_wp(path):
    if not path or not os.path.isfile(path): return
    im = Image.open(path).resize((W, H), Image.LANCZOS)
    wp_ref[0] = ImageTk.PhotoImage(im); bg_lbl.config(image=wp_ref[0])
    open(WP_CFG, "w").write(path)
def set_wallpaper():
    p = filedialog.askopenfilename(initialdir=os.path.expanduser("~/ZocoOS-Home/Pictures"), title="Select Wallpaper", filetypes=[("Images", "*.jpg *.jpeg *.png *.gif")])
    if p: apply_wp(p)
if os.path.isfile(WP_CFG): apply_wp(open(WP_CFG).read().strip())
'''
old_wp = '''def set_wallpaper():
    p = filedialog.askopenfilename(title="Select PNG/GIF Wallpaper", filetypes=[("Images", "*.png *.gif")])
    if p: wp_ref[0] = tk.PhotoImage(file=p); bg_lbl.config(image=wp_ref[0])'''

code = code.replace(old_wp, wp_engine)
code = code.replace('subprocess.Popen([term_bin, "--title=sarvam@zocoos: ~"], env=env)', 'subprocess.Popen([term_bin, "--working-directory=" + os.path.expanduser("~/ZocoOS-Home"), "--title=sarvam@zocoos: ~"], env=env)')
open("/home/sarvam/ZocoOS-UI/zoco_desktop.py", "w").write(code)
print("Upgraded wallpaper engine & terminal home!")
