import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import khamo_render as K
from khamo_scenes import thumb_anim, spring_anim
from styles import STYLES
from PIL import Image, ImageFont
R = K.R
F_SFX = ImageFont.truetype(R.FONT, 170, layout_engine=ImageFont.Layout.RAQM)
def scene(i, u):
    sh = K.SHOTS[i]; img, ex = K.bg(sh["s"]); img = img.copy()
    if sh.get("anim"): sh["anim"](ex)(img, u, 4.0)
    return img
shots = [(0, 0.5, None), (12, 0.9, None), (13, 0.75, ("ซู่ววว!", (900, 700)))]
names = ["original"] + list(STYLES)
cells = []
for i, u, sfx in shots:
    src = scene(i, u); row = []
    for n in names:
        if n == "original": im = src
        elif n == "comic": im = STYLES[n](src, burst_center=(648, 1100) if i == 13 else None, sfx=sfx, font=F_SFX)
        else: im = STYLES[n](src)
        im = im.resize((1080, 1920), Image.LANCZOS); R.draw_sub(im, K.SHOTS[i]["t"])
        im.save(f"styletest/s{i:02d}_{n}.jpg", quality=88); row.append(im.resize((360, 640)))
    cells.append(row)
sheet = Image.new("RGB", (360 * len(names), 640 * len(cells)), "white")
for r, row in enumerate(cells):
    for c, im in enumerate(row): sheet.paste(im, (c * 360, r * 640))
sheet.save("styletest/sheet.jpg", quality=85); print("ok")
