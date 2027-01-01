import os
from PIL import Image, ImageDraw

wp_dir = os.path.expanduser("~/ZocoOS-Home/Pictures/Wallpapers")
os.makedirs(wp_dir, exist_ok=True)
for name, c1, c2 in [("Zoco_Aurora.jpg", (11,17,32), (37,99,235)), ("Zoco_Sunset.jpg", (24,12,46), (219,39,119)), ("Zoco_Emerald.jpg", (6,24,20), (16,185,129))]:
    img = Image.new("RGB", (1920, 1080))
    draw = ImageDraw.Draw(img)
    for y in range(1080):
        r = int(c1[0] + (c2[0]-c1[0])*(y/1080)); g = int(c1[1] + (c2[1]-c1[1])*(y/1080)); b = int(c1[2] + (c2[2]-c1[2])*(y/1080))
        draw.line([(0, y), (1920, y)], fill=(r, g, b))
    img.save(os.path.join(wp_dir, name), quality=92)
print("Generated 3 HD JPG wallpapers in ~/ZocoOS-Home/Pictures/Wallpapers!")
