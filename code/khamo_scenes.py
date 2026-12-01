"""Scenes for the Doi Khamo holy-well episode (บ่อน้ำทิพย์ดอยขะม้อ). Same Lanna-mural style as scenes.py."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from art import *
from scenes import base_landscape

WATER = (120, 156, 168); WATERL = (178, 206, 204); NAGA = (96, 128, 84)

# ---------- helpers ----------
def dome_hill(d, cx, base, h, w, seed=1, col=GREEN):
    """Rounded forested hill (Doi Khamo is a dome, not a hooked peak). Returns top point."""
    pts = []
    for i in range(61):
        t = i / 60; x = cx + (t - 0.5) * 2 * w
        y = base - h * (math.sin(math.pi * t) ** 1.6)
        pts.append((x, y))
    d.polygon(pts + [(cx + w, SH + 10), (cx - w, SH + 10)], fill=col, outline=DARK)
    d.line(pts, fill=DARK, width=5)
    rnd = random.Random(seed)
    for _ in range(70):
        t = rnd.uniform(0.04, 0.96); x = cx + (t - 0.5) * 2 * w
        ytop = base - h * (math.sin(math.pi * t) ** 1.6)
        y = ytop + rnd.uniform(20, base - ytop)
        r = rnd.uniform(16, 30); c = rnd.choice([DGREEN, (84, 100, 64), mix(col, DARK, 0.2)])
        d.ellipse([x - r, y - r, x + r, y + r], fill=c, outline=mix(c, DARK, 0.4), width=2)
    return (cx, base - h)

def naga_stairs(d, pts, w0=70, w1=22):
    """Staircase with naga balustrades following a polyline from bottom to top."""
    n = len(pts)
    L, R = [], []
    for i, (x, y) in enumerate(pts):
        w = lerp(w0, w1, i / (n - 1))
        L.append((x - w, y)); R.append((x + w, y))
    d.polygon(L + R[::-1], fill=CREAM, outline=DARK)
    for i in range(n - 1):
        for k in range(6):
            t = k / 6
            a = (lerp(L[i][0], L[i + 1][0], t), lerp(L[i][1], L[i + 1][1], t))
            b = (lerp(R[i][0], R[i + 1][0], t), lerp(R[i][1], R[i + 1][1], t))
            d.line([a, b], fill=mix(CREAM, DARK, 0.35), width=2)
    for side in (L, R):
        d.line(side, fill=NAGA, width=14, joint="curve")
        d.line(side, fill=GOLD, width=4, joint="curve")
    for (x, y), sgn in ((L[0], -1), (R[0], 1)):  # naga heads
        d.polygon([(x, y), (x + sgn * 30, y - 70), (x + sgn * 70, y - 90), (x + sgn * 50, y - 40)], fill=NAGA, outline=DARK)
        d.ellipse([x + sgn * 40 - 8, y - 80, x + sgn * 40 + 8, y - 64], fill=GOLD)

def khonto(d, x, y, s, col=GOLD):
    """Lanna water vessel (คนโท) standing on y."""
    d.ellipse([x - 0.5 * s, y - 1.0 * s, x + 0.5 * s, y], fill=col, outline=DARK, width=max(3, int(s * 0.04)))
    d.rectangle([x - 0.12 * s, y - 1.55 * s, x + 0.12 * s, y - 0.9 * s], fill=col, outline=DARK, width=max(3, int(s * 0.04)))
    d.ellipse([x - 0.2 * s, y - 1.65 * s, x + 0.2 * s, y - 1.5 * s], fill=mix(col, CREAM, 0.3), outline=DARK, width=3)
    for k in (0.35, 0.6):
        d.arc([x - 0.48 * s, y - (k + 0.15) * s, x + 0.48 * s, y - (k - 0.15) * s], 10, 170, fill=mix(col, DARK, 0.4), width=3)

def phan(d, x, y, s, col=GOLD):
    """Footed tray (พาน); top surface at y."""
    d.ellipse([x - 0.8 * s, y - 0.12 * s, x + 0.8 * s, y + 0.12 * s], fill=col, outline=DARK, width=4)
    d.polygon([(x - 0.15 * s, y + 0.08 * s), (x + 0.15 * s, y + 0.08 * s), (x + 0.4 * s, y + 0.6 * s), (x - 0.4 * s, y + 0.6 * s)], fill=mix(col, DARK, 0.12), outline=DARK)

def well_mouth(d, cx, cy, rx, ry, water=True, dry=False):
    d.ellipse([cx - rx * 1.25, cy - ry * 1.4, cx + rx * 1.25, cy + ry * 1.4], fill=ROCK, outline=DARK, width=5)
    rnd = random.Random(int(cx))
    for a in range(0, 360, 24):
        bx = cx + math.cos(math.radians(a)) * rx * 1.12; by = cy + math.sin(math.radians(a)) * ry * 1.25
        boulder(d, bx, by, rnd.uniform(26, 40), rnd)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(30, 24, 20), outline=DARK, width=5)
    if water and not dry:
        d.ellipse([cx - rx * 0.55, cy - ry * 0.35, cx + rx * 0.55, cy + ry * 0.55], fill=mix(WATER, DARK, 0.45))
        d.arc([cx - rx * 0.4, cy - ry * 0.2, cx + rx * 0.3, cy + ry * 0.3], 200, 330, fill=WATERL, width=4)

def hilltop_ground(img, d, y=1500, col=(170, 150, 108)):
    d.polygon([(-50, y + 80), (300, y), (1000, y - 30), (SW + 50, y + 60), (SW + 50, SH), (-50, SH)], fill=col, outline=DARK)
    rnd = random.Random(y)
    for _ in range(30):
        x, yy = rnd.uniform(0, SW), rnd.uniform(y + 80, SH)
        d.arc([x - 70, yy - 14, x + 70, yy + 14], 190, 340, fill=mix(col, DARK, 0.3), width=3)

def rays(d, cx, cy, r, col=(240, 206, 130), step=12, width=4):
    for a in range(0, 360, step):
        d.line([(cx, cy), (cx + math.cos(math.radians(a)) * r, cy + math.sin(math.radians(a)) * r)], fill=col, width=width)

# ---------- scenes ----------
def k_well(warm=False):
    img = new((60, 66, 84), (120, 110, 92)) if not warm else new((214, 150, 90), (226, 196, 140))
    d = ImageDraw.Draw(img)
    clouds(d, 300, 201, 3, col=(120, 120, 130) if not warm else CREAM)
    ridge(d, 1150, 220, 202, mix(INDIGO, SKY, 0.3 if not warm else 0.5))
    hilltop_ground(img, d, 1250, (120, 108, 84) if not warm else (176, 150, 104))
    for x in (130, 1170):
        tree(d, x, 1380, 2.2, random.Random(x))
    well_mouth(d, 648, 1750, 360, 170)
    if warm:
        glow(img, 648, 1700, 420, (255, 210, 140), 110)
    else:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.polygon([(560, 0), (760, 0), (760, 1720), (540, 1720)], fill=(250, 236, 196, 70))
        lay = lay.filter(ImageFilter.GaussianBlur(30)); img.paste(lay, (0, 0), lay)
    return finish(img)

def k_woman(rope=False):
    img = new(SKY, SAND); d = ImageDraw.Draw(img)
    clouds(d, 260, 211, 3)
    ridge(d, 1100, 240, 212, mix(INDIGO, SKY, 0.5))
    mist(img, 1080, 160); d = ImageDraw.Draw(img)
    hilltop_ground(img, d, 1250)
    well_mouth(d, 820, 1660, 250, 120)
    if rope:
        for x in (520, 1120):
            d.rectangle([x - 12, 1380, x + 12, 1700], fill=BROWN, outline=DARK, width=3)
        d.line([(520, 1420), (820, 1470), (1120, 1420)], fill=RED, width=8, joint="curve")
        L, R = person(d, 230, 2080, 700, "villager", pose={"r": (0.12, 0.3), "l": (-0.1, 0.3)}, face=1, col=(150, 70, 80))
    else:
        L, R = person(d, 380, 2120, 820, "villager", pose={"r": (0.2, 0.32), "l": (-0.1, 0.3), "stride": 0.04}, face=1, col=(150, 70, 80))
        khonto(d, R[0] + 25, R[1] + 120, 90, (176, 120, 70))
    return finish(img)

def k_vessel(stream=False, plain=False):
    img = new((120, 40, 34), (80, 26, 24)); d = ImageDraw.Draw(img)
    # ceremonial backdrop: red cloth with gold pattern
    for y in range(120, SH, 160):
        for x in range(60 if (y // 160) % 2 else 140, SW, 160):
            d.polygon([(x, y - 26), (x + 20, y), (x, y + 26), (x - 20, y)], outline=(196, 150, 70), width=3)
    d.rectangle([0, 1820, SW, SH], fill=(150, 110, 60), outline=DARK)
    glow(img, 648, 1300, 520, (255, 210, 130), 140)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 2080, SW, SH], fill=(130, 94, 52), outline=DARK)
    phan(d, 648, 2000, 260)
    khonto(d, 648, 1990, 300)
    for x in (300, 996):
        d.rectangle([x - 14, 1560, x + 14, 1800], fill=CREAM, outline=DARK, width=3)
        flame(d, x, 1560, 50)
    if stream:
        d.line([(648, 0), (648, 1500)], fill=WATERL, width=26)
        d.line([(640, 0), (640, 1500)], fill=(230, 240, 236), width=8)
    return finish(img)

def k_hill(mood="day", stairs=True):
    if mood == "sunset":
        img = new((210, 120, 72), (232, 190, 128)); d = ImageDraw.Draw(img)
        d.ellipse([920, 560, 1120, 760], fill=(244, 188, 96), outline=DARK, width=3)
    elif mood == "dawn":
        img = new((226, 176, 132), (230, 206, 160)); d = ImageDraw.Draw(img)
        d.ellipse([160, 700, 330, 870], fill=(248, 210, 130), outline=DARK, width=3)
    else:
        img = new(SKY, SAND); d = ImageDraw.Draw(img)
    clouds(d, 280, 221, 4)
    ridge(d, 1150, 260, 222, mix(INDIGO, SKY, 0.5))
    mist(img, 1120, 200); d = ImageDraw.Draw(img)
    top = dome_hill(d, 648, 1900, 1050, 760, seed=223)
    chedi(d, top[0], top[1] + 20, 110)
    if stairs:
        path = [(560, 1900), (700, 1700), (580, 1500), (690, 1300), (610, 1120), (648, 900)]
        naga_stairs(d, path, 60, 18)
    mist(img, 1750, 220); d = ImageDraw.Draw(img)
    fields(d, 1950, SH, 224)
    for x in (170, 1120):
        village_house(d, x, 2160, 150)
    return finish(img)

def k_buddha_ridge():
    img, d = base_landscape(231)
    d = ImageDraw.Draw(img)
    dome_hill(d, 900, 1500, 560, 520, seed=232, col=mix(GREEN, SKY, 0.15))
    mist(img, 1400, 200); d = ImageDraw.Draw(img)
    d.rectangle([0, 1600, SW, SH], fill=LGREEN)
    d.polygon([(-50, 2050), (SW + 50, 1760), (SW + 50, 1880), (-50, 2190)], fill=SAND, outline=DARK)
    forest(d, 1620, 1760, 8, 233, 1.0)
    person(d, 300, 2100, 640, "monk", pose={"stride": 0.05}, col=(170, 100, 50), noface=True, face=1)
    person(d, 520, 2050, 680, "monk", pose={"stride": 0.05}, col=(180, 108, 46), noface=True, face=1)
    glow(img, 870, 1500, 300, (255, 230, 160), 120); d = ImageDraw.Draw(img)
    person(d, 870, 1990, 820, "buddha", pose={"stride": 0.06}, noface=True, face=1)
    forest(d, 2180, 2330, 6, 234, 1.6)
    return finish(img)

def k_alms():
    img = new(SKY, SAND); d = ImageDraw.Draw(img)
    clouds(d, 300, 241, 3)
    ridge(d, 1000, 260, 242, mix(INDIGO, SKY, 0.5))
    mist(img, 1000, 180); d = ImageDraw.Draw(img)
    hilltop_ground(img, d, 1050, ROCK)
    # flat stone with alms bowl, robe edge at the side
    d.polygon([(250, 1220), (1050, 1180), (1150, 1380), (180, 1420)], fill=(170, 160, 136), outline=DARK)
    d.line([(250, 1220), (1050, 1180)], fill=DARK, width=5)
    x, y, r = 648, 1180, 190
    d.chord([x - r, y - r * 1.3, x + r, y + r * 0.5], 0, 180, fill=(40, 36, 34), outline=DARK, width=6)
    d.ellipse([x - r, y - r * 0.5, x + r, y - r * 0.05], fill=(64, 56, 50), outline=DARK, width=5)
    d.arc([x - r * 0.8, y - r * 0.35, x + r * 0.2, y + r * 0.2], 120, 200, fill=(120, 110, 100), width=4)
    d.ellipse([x - r * 0.45, y + r * 0.35, x + r * 0.45, y + r * 0.6], fill=(150, 112, 60), outline=DARK, width=4)
    # robe folds entering from the right edge
    d.polygon([(1050, 1300), (SW + 50, 1200), (SW + 50, 1900), (1120, 1800), (1000, 1550)], fill=RED, outline=DARK)
    for k in range(4):
        d.line([(1070 + k * 50, 1320 - k * 20), (1120 + k * 45, 1790)], fill=mix(RED, DARK, 0.35), width=4)
    return finish(img)

def k_hot_sun(dry_hill=False):
    img = new((226, 170, 96), (230, 200, 140)); d = ImageDraw.Draw(img)
    rays(d, 648, 520, 600, (236, 196, 120), 10, 6)
    d.ellipse([468, 340, 828, 700], fill=(246, 200, 96), outline=DARK, width=5)
    hilltop_ground(img, d, 1200, (196, 160, 104))
    rnd = random.Random(251)
    for _ in range(26):  # cracks
        x, y = rnd.uniform(0, SW), rnd.uniform(1300, SH)
        pts = [(x, y)]
        for k in range(5):
            x += rnd.uniform(-60, 60); y += rnd.uniform(10, 50); pts.append((x, y))
        d.line(pts, fill=mix((196, 160, 104), DARK, 0.5), width=3)
    for _ in range(9):
        boulder(d, rnd.uniform(80, SW - 80), rnd.uniform(1350, 2200), rnd.uniform(40, 90), rnd)
    for x in (180, 1100):  # bare trees
        d.line([(x, 1500), (x, 1150)], fill=BROWN, width=16)
        for a in (-40, -15, 20, 45):
            d.line([(x, 1250), (x + math.sin(math.radians(a)) * 180, 1250 - math.cos(math.radians(a)) * 150)], fill=BROWN, width=7)
    if dry_hill:
        for k in range(6):
            y = 1000 + k * 120
            d.arc([100 + k * 60, y - 30, 700 + k * 60, y + 30], 200, 340, fill=(236, 214, 170), width=4)
        mist(img, 1500, 300, 110, (220, 190, 140))
    return finish(img)

def k_disciples():
    img = new((222, 178, 112), (226, 200, 146)); d = ImageDraw.Draw(img)
    d.ellipse([1000, 300, 1180, 480], fill=(246, 200, 96), outline=DARK, width=4)
    hilltop_ground(img, d, 1150, (186, 156, 106))
    rnd = random.Random(261)
    for _ in range(14):
        boulder(d, rnd.uniform(0, SW), rnd.uniform(1200, 1700), rnd.uniform(70, 140), rnd)
    person(d, 280, 1950, 640, "monk", pose={"r": (0.18, -0.05), "stride": 0.06}, face=-1, col=(176, 104, 48))
    person(d, 760, 2050, 720, "monk", pose={"l": (-0.2, 0.0), "r": (0.1, 0.3), "stride": 0.05}, face=1, col=(186, 112, 52))
    person(d, 1100, 1800, 480, "monk", pose={"r": (0.15, -0.02)}, face=1, col=(170, 100, 50))
    for _ in range(6):
        boulder(d, rnd.uniform(0, SW), rnd.uniform(2100, 2300), rnd.uniform(90, 160), rnd)
    return finish(img)

def k_fridge():
    img = new((214, 204, 180), (196, 184, 160)); d = ImageDraw.Draw(img)
    # modern kitchen: tiles, fridge, window to the city
    for y in range(0, 1500, 90):
        for x in range(0 if (y // 90) % 2 else -45, SW, 90):
            d.rectangle([x, y, x + 88, y + 88], outline=mix((214, 204, 180), DARK, 0.25), width=2)
    d.rectangle([60, 300, 460, 760], fill=(160, 186, 190), outline=DARK, width=8)
    for k in range(4):
        d.rectangle([90 + k * 90, 560 - k * 60, 160 + k * 90, 760], fill=CREAM, outline=DARK, width=2)
    d.rectangle([0, 1500, SW, SH], fill=(150, 120, 84), outline=DARK)
    fx0, fy0, fx1, fy1 = 640, 520, 1160, 1900
    d.rectangle([fx0, fy0, fx1, fy1], fill=(226, 228, 220), outline=DARK, width=6)
    d.rectangle([fx0 - 300, fy0 + 380, fx0, fy1 - 200], fill=(236, 238, 230), outline=DARK, width=6)  # open door
    glow(img, 900, 1150, 330, (240, 250, 255), 150); d = ImageDraw.Draw(img)
    for y in (900, 1250, 1600):
        d.line([(fx0 + 30, y), (fx1 - 30, y)], fill=(170, 180, 180), width=8)
    for k in range(5):
        x = 720 + k * 85
        d.rectangle([x, 1100, x + 50, 1240], fill=(170, 214, 226), outline=DARK, width=3)
        d.rectangle([x + 15, 1080, x + 35, 1100], fill=(60, 110, 160), outline=DARK, width=2)
    L, R = person(d, 380, 2150, 900, "modern", pose={"r": (0.45, -0.05), "l": (-0.08, 0.32)}, face=1, col=(60, 110, 130))
    d.rectangle([R[0] - 10, R[1] - 90, R[0] + 40, R[1] + 40], fill=(170, 214, 226), outline=DARK, width=4)
    return finish(img)

def k_hands(glowing=True):
    img = new((60, 40, 30), (110, 70, 40)); d = ImageDraw.Draw(img)
    if glowing:
        glow(img, 648, 850, 700, (255, 200, 110), 200); d = ImageDraw.Draw(img)
        rays(d, 648, 850, 900, (236, 190, 110), 10, 4)
    # robe (red, Buddha) with hands in prayer, no face — framed from chest
    d.polygon([(150, SH), (250, 1500), (520, 1300), (776, 1300), (1046, 1500), (1146, SH)], fill=RED, outline=DARK)
    d.polygon([(648, 1300), (776, 1300), (900, 1600), (700, 1500)], fill=GOLD, outline=DARK)
    for k in range(5):
        d.arc([300 + k * 40, 1500 + k * 60, 1000 - k * 40, 2600], 200, 340, fill=mix(RED, DARK, 0.35), width=4)
    hx, hy = 648, 900
    d.polygon([(hx - 70, hy + 260), (hx - 60, hy - 40), (hx, hy - 160), (hx + 60, hy - 40), (hx + 70, hy + 260)], fill=GOLD, outline=DARK)
    d.line([(hx, hy - 160), (hx, hy + 260)], fill=DARK, width=4)
    for k in range(3):
        d.line([(hx - 60, hy + k * 40), (hx - 20, hy - 20 + k * 40)], fill=mix(GOLD, DARK, 0.4), width=3)
        d.line([(hx + 60, hy + k * 40), (hx + 20, hy - 20 + k * 40)], fill=mix(GOLD, DARK, 0.4), width=3)
    return finish(img)

def k_thumb():
    img = new((186, 170, 136), (150, 136, 108)); d = ImageDraw.Draw(img)
    # extreme close-up: rock surface, golden hand from top
    rnd = random.Random(281)
    for _ in range(60):
        x, y = rnd.uniform(0, SW), rnd.uniform(0, SH)
        d.arc([x - 140, y - 30, x + 140, y + 30], 190, 340, fill=(126, 112, 90), width=5)
    for _ in range(18):
        boulder(d, rnd.uniform(0, SW), rnd.uniform(1800, SH), rnd.uniform(60, 120), rnd)
    return finish(img), (648, 1800)

def thumb_anim(pt, press_only=False):
    x0, y0 = pt
    def anim(img, t, dur):
        u = min(1, t / (dur * 0.55))
        e = 0.5 - 0.5 * math.cos(math.pi * u)
        y = lerp(y0 - 500, y0 - 40, e)
        if press_only is False and t > dur * 0.6:
            y = lerp(y0 - 40, y0 - 90, min(1, (t - dur * 0.6) / (dur * 0.3)))
        d = ImageDraw.Draw(img)
        if u >= 1:
            glow(img, x0, y0, 160, (255, 230, 160), 160); d = ImageDraw.Draw(img)
            d.ellipse([x0 - 70, y0 - 30, x0 + 70, y0 + 30], fill=(110, 96, 76), outline=DARK, width=4)
        # robe sleeve + hand + thumb (gold), coming from top
        d.polygon([(x0 - 260, -50), (x0 + 200, -50), (x0 + 160, y - 560), (x0 - 200, y - 520)], fill=RED, outline=DARK)
        d.rounded_rectangle([x0 - 170, y - 560, x0 + 150, y - 160], 80, fill=GOLD, outline=DARK, width=6)
        d.rounded_rectangle([x0 - 55, y - 260, x0 + 55, y + 30], 50, fill=GOLD, outline=DARK, width=6)
        d.arc([x0 - 40, y - 60, x0 + 40, y + 10], 200, 340, fill=mix(GOLD, DARK, 0.4), width=4)
        for k in range(3):
            d.line([(x0 - 150 + k * 90, y - 400), (x0 - 150 + k * 90, y - 200)], fill=mix(GOLD, DARK, 0.35), width=4)
    return anim

def k_spring():
    img = new((180, 170, 140), (150, 134, 104)); d = ImageDraw.Draw(img)
    hilltop_ground(img, d, 1250, ROCK)
    rnd = random.Random(291)
    for _ in range(12):
        boulder(d, rnd.uniform(0, SW), rnd.uniform(1350, 2200), rnd.uniform(60, 110), rnd)
    d.ellipse([548, 1640, 748, 1720], fill=(70, 60, 50), outline=DARK, width=5)
    return finish(img), (648, 1680)

def spring_anim(pt):
    x0, y0 = pt
    rnd = random.Random(7)
    drops = [(rnd.uniform(-1, 1), rnd.uniform(0.6, 1.0), rnd.uniform(0, 0.6)) for _ in range(60)]
    def anim(img, t, dur):
        u = min(1, max(0, (t - 0.15) / 0.5))
        if u <= 0: return
        h = 1200 * (1 - (1 - u) ** 3)
        glow(img, x0, y0 - h * 0.5, 260, (230, 250, 250), int(120 * u))
        d = ImageDraw.Draw(img)
        d.polygon([(x0 - 40, y0), (x0 - 16, y0 - h), (x0 + 16, y0 - h), (x0 + 40, y0)], fill=WATERL, outline=mix(WATER, DARK, 0.3))
        d.line([(x0 - 6, y0), (x0 - 4, y0 - h)], fill=(236, 246, 244), width=8)
        for dx, sp, ph in drops:
            k = ((t * sp + ph) % 1.0)
            x = x0 + dx * 360 * k; y = y0 - h + 900 * k * k - 300 * k
            r = 10 + 8 * (1 - k)
            d.ellipse([x - r, y - r, x + r, y + r], fill=WATERL, outline=mix(WATER, DARK, 0.4), width=2)
    return anim

def k_radiance():
    img = new((230, 196, 130), (226, 206, 160)); d = ImageDraw.Draw(img)
    rays(d, 648, 900, 1400, (244, 214, 140), 8, 8)
    glow(img, 648, 900, 380, (255, 240, 190), 210); d = ImageDraw.Draw(img)
    clouds(d, 400, 301, 4)
    top = dome_hill(d, 648, 1950, 900, 820, seed=302)
    d.ellipse([top[0] - 60, top[1] + 30, top[0] + 60, top[1] + 80], fill=WATER, outline=DARK, width=4)
    mist(img, 1800, 260)
    return finish(img)

def k_pool():
    img = new((24, 26, 30), (40, 44, 48)); d = ImageDraw.Draw(img)
    # looking down into the well: concentric rock rings, water at bottom
    for k, r in enumerate(range(1100, 400, -100)):
        c = mix(ROCK, (30, 26, 22), k / 7)
        d.ellipse([648 - r, 1250 - r * 0.9, 648 + r, 1250 + r * 0.9], fill=c, outline=DARK, width=4)
    d.ellipse([648 - 380, 1250 - 330, 648 + 380, 1250 + 330], fill=mix(WATER, DARK, 0.25), outline=DARK, width=5)
    glow(img, 600, 1180, 220, (230, 246, 240), 120)
    return finish(img), (648, 1250)

def ripple_anim(pt):
    x0, y0 = pt
    def anim(img, t, dur):
        d = ImageDraw.Draw(img)
        for k in range(4):
            r = ((t * 120 + k * 90) % 360)
            a = 1 - r / 360
            if r < 10: continue
            c = mix(mix(WATER, DARK, 0.25), (236, 246, 244), a)
            d.ellipse([x0 - r, y0 - r * 0.86, x0 + r, y0 + r * 0.86], outline=c, width=max(2, int(6 * a)))
    return anim

def k_section():
    img = new(CREAM, (220, 200, 160)); d = ImageDraw.Draw(img)
    clouds(d, 260, 311, 3)
    # cross-section of hilltop
    d.polygon([(-50, 760), (400, 700), (900, 690), (SW + 50, 740), (SW + 50, SH), (-50, SH)], fill=ROCK, outline=DARK)
    rnd = random.Random(312)
    for _ in range(40):
        x, y = rnd.uniform(0, SW), rnd.uniform(800, SH)
        d.arc([x - 100, y - 20, x + 100, y + 20], 190, 340, fill=ROCKD, width=4)
    for x in (150, 1150):
        tree(d, x, 740, 1.6, random.Random(x))
    sx0, sx1, sy0, sy1 = 460, 836, 700, 1760  # shaft 3 m wide, 6 m deep (approx 1:2.8 for drama)
    d.rectangle([sx0, sy0, sx1, sy1], fill=(36, 28, 22), outline=DARK, width=6)
    d.rectangle([sx0 + 6, sy1 - 260, sx1 - 6, sy1 - 6], fill=WATER)
    d.line([(sx0 + 6, sy1 - 260), (sx1 - 6, sy1 - 260)], fill=WATERL, width=6)
    # dimension arrows
    def arrow(a, b):
        d.line([a, b], fill=RED, width=8)
        for p, q in ((a, b), (b, a)):
            ang = math.atan2(q[1] - p[1], q[0] - p[0])
            d.polygon([p, (p[0] + 40 * math.cos(ang + 0.4), p[1] + 40 * math.sin(ang + 0.4)), (p[0] + 40 * math.cos(ang - 0.4), p[1] + 40 * math.sin(ang - 0.4))], fill=RED)
    arrow((sx1 + 60, sy0), (sx1 + 60, sy1))
    arrow((sx0, sy0 - 60), (sx1, sy0 - 60))
    return finish(img)

def k_dry_well():
    img = new((150, 140, 120), (176, 160, 130)); d = ImageDraw.Draw(img)
    hilltop_ground(img, d, 1150, (176, 156, 116))
    well_mouth(d, 648, 1650, 360, 170, dry=True)
    rnd = random.Random(321)
    for _ in range(8):
        boulder(d, rnd.uniform(400, 900), rnd.uniform(1610, 1700), rnd.uniform(20, 40), rnd)
    img = finish(img)
    a = img.convert("L").convert("RGB")
    return Image.blend(img, a, 0.55)

def k_chedi():
    img = new(SKY, SAND); d = ImageDraw.Draw(img)
    clouds(d, 260, 331, 4)
    d.rectangle([0, 1700, SW, SH], fill=(196, 180, 140), outline=DARK)
    for x in range(-40, SW, 260):  # cloister roofs
        d.polygon([(x, 1700), (x + 130, 1560), (x + 260, 1700)], fill=(150, 70, 50), outline=DARK)
    chedi(d, 648, 1720, 900)
    glow(img, 648, 900, 300, (255, 236, 170), 110); d = ImageDraw.Draw(img)
    # water pouring through a trough (ฮางริน) onto the chedi
    d.line([(1250, 700), (760, 1150)], fill=BROWN, width=26)
    d.line([(1250, 700), (760, 1150)], fill=NAGA, width=12)
    d.line([(760, 1150), (740, 1450)], fill=WATERL, width=12)
    for x in (120, 1180):
        d.ellipse([x - 40, 1780, x + 40, 1860], fill=(236, 200, 90), outline=DARK, width=3)
    return finish(img)

def k_procession(era=0):
    img = new(SKY, SAND) if era == 0 else new((200, 184, 150), SAND)
    d = ImageDraw.Draw(img)
    clouds(d, 260, 341 + era, 4)
    dome_hill(d, 1000, 1350, 500, 520, seed=342, col=mix(GREEN, SKY, 0.3))
    mist(img, 1300, 200); d = ImageDraw.Draw(img)
    d.rectangle([0, 1400, SW, SH], fill=LGREEN)
    d.polygon([(-50, 1900), (SW + 50, 1650), (SW + 50, 1800), (-50, 2080)], fill=SAND, outline=DARK)
    cols = [(150, 70, 80), WHITE, (110, 90, 130)] if era == 0 else [WHITE, (60, 90, 120), (176, 140, 80)]
    xs = [120, 330, 760, 1000, 1200]
    for i, x in enumerate(xs):
        y = lerp(2060, 1760, x / SW)
        person(d, x, y, 520, "villager", pose={"stride": 0.05, "r": (0.15, 0.1)}, face=1, col=cols[i % 3])
    # palanquin with vessel
    px, py = 545, lerp(2060, 1760, 545 / SW) - 250
    d.line([(px - 260, py + 30), (px + 260, py - 10)], fill=BROWN, width=16)
    d.rectangle([px - 110, py - 40, px + 110, py + 20], fill=RED, outline=DARK, width=4)
    d.polygon([(px - 130, py - 330), (px + 130, py - 330), (px, py - 470)], fill=GOLD, outline=DARK)
    for sx in (-110, 110):
        d.line([(px + sx, py - 40), (px + sx, py - 330)], fill=DARK, width=6)
    khonto(d, px, py - 40, 150)
    return finish(img)

THAI = [(97.4, 18.5), (98.0, 20.0), (99.5, 20.3), (100.1, 20.4), (100.5, 19.5), (101.2, 19.6), (101.0, 18.0), (102.0, 18.2),
        (103.0, 18.4), (104.0, 17.8), (104.8, 16.5), (105.6, 15.7), (105.3, 14.3), (103.0, 14.3), (102.3, 13.6), (102.5, 12.2),
        (101.5, 12.7), (100.9, 13.4), (100.1, 13.4), (99.9, 12.0), (99.2, 10.3), (99.8, 9.2), (100.3, 8.4), (101.0, 6.9),
        (101.8, 6.0), (101.1, 5.8), (100.2, 6.5), (99.7, 7.0), (98.3, 8.0), (98.6, 10.0), (98.7, 11.0), (99.1, 12.5),
        (98.7, 14.0), (98.2, 15.2), (98.6, 16.2), (97.8, 17.0)]
def geo(lon, lat): return (78 + (lon - 96.5) * 120, 330 + (20.8 - lat) * 120)
LAMPHUN = geo(99.0, 18.58); BANGKOK = geo(100.5, 13.75)

def k_map():
    img = new(CREAM, (222, 204, 164)); d = ImageDraw.Draw(img)
    poly = [geo(*p) for p in THAI]
    d.polygon(poly, fill=(196, 176, 120), outline=DARK)
    d.line(poly + [poly[0]], fill=DARK, width=5)
    m = Image.new("L", (SW, SH), 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    rnd = random.Random(351); dots = []
    while len(dots) < 76:
        x, y = rnd.uniform(0, SW), rnd.uniform(0, SH)
        if m.getpixel((int(x), int(y))) and math.dist((x, y), BANGKOK) > 60 and math.dist((x, y), LAMPHUN) > 60:
            dots.append((x, y))
    k_map.dots = dots
    for x, y in dots:
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(196, 50, 40), outline=DARK, width=2)
    d.ellipse([BANGKOK[0] - 24, BANGKOK[1] - 24, BANGKOK[0] + 24, BANGKOK[1] + 24], fill=GOLD, outline=DARK, width=4)
    d.ellipse([LAMPHUN[0] - 20, LAMPHUN[1] - 20, LAMPHUN[0] + 20, LAMPHUN[1] + 20], fill=WATER, outline=DARK, width=4)
    return finish(img)

def map_anim():
    a, b = LAMPHUN, BANGKOK
    ctrl = (a[0] + 260, (a[1] + b[1]) / 2)
    curve = [(lerp(lerp(a[0], ctrl[0], t), lerp(ctrl[0], b[0], t), t), lerp(lerp(a[1], ctrl[1], t), lerp(ctrl[1], b[1], t), t)) for t in [i / 40 for i in range(41)]]
    def anim(img, t, dur):
        u = min(1, max(0, (t - 0.2) / 1.2)); n = max(2, int(u * 40) + 1)
        d = ImageDraw.Draw(img)
        d.line(curve[:n], fill=(120, 30, 24), width=16, joint="curve")
        d.line(curve[:n], fill=(80, 140, 170), width=10, joint="curve")
        x, y = curve[n - 1]
        d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=WATERL, outline=DARK, width=4)
        if t > 1.4:  # other provinces' lines converge
            v = min(1, (t - 1.4) / 1.2)
            for (px, py) in getattr(k_map, "dots", []):
                d.line([(px, py), (lerp(px, b[0], v), lerp(py, b[1], v))], fill=(196, 50, 40), width=3)
    return anim

STAIR_PATH = [(260, 2250), (600, 2050), (420, 1830), (720, 1620), (560, 1400), (820, 1180), (700, 980), (860, 780)]
def k_stairs(steep=False):
    img = new(SKY, SAND); d = ImageDraw.Draw(img)
    clouds(d, 240, 361, 4)
    if steep:
        d.polygon([(-50, SH), (-50, 900), (SW + 50, 200), (SW + 50, SH)], fill=GREEN, outline=DARK)
        path = [(200, 2300), (420, 1800), (640, 1300), (860, 800), (1060, 300)]
        naga_stairs(d, path, 150, 60)
        forest(d, 1600, 2300, 8, 362, 1.4)
        d = ImageDraw.Draw(img)
        person(d, 520, 1640, 560, "modern", pose={"l": (-0.15, 0.32), "r": (0.18, 0.2), "stride": 0.05}, face=1, col=(60, 110, 130))
        person(d, 300, 2120, 600, "modern", pose={"r": (0.2, 0.3), "l": (-0.05, 0.36)}, face=1, col=(180, 70, 50))
    else:
        dome_hill(d, 648, 2350, 1700, 820, seed=363)
        naga_stairs(d, STAIR_PATH, 70, 20)
        chedi(d, 880, 780, 120)
        mist(img, 1100, 220)
    return finish(img)

def stairs_anim():
    path = STAIR_PATH
    segs = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]
    total = sum(segs)
    def anim(img, t, dur):
        u = min(1, max(0, (t - 0.2) / (dur * 0.7))); want = u * total
        pts = [path[0]]; acc = 0
        for i, sl in enumerate(segs):
            if acc + sl <= want: pts.append(path[i + 1]); acc += sl
            else:
                f = (want - acc) / sl
                pts.append((lerp(path[i][0], path[i + 1][0], f), lerp(path[i][1], path[i + 1][1], f))); break
        d = ImageDraw.Draw(img)
        if len(pts) > 1:
            d.line(pts, fill=(120, 30, 24), width=14, joint="curve")
            d.line(pts, fill=(196, 50, 40), width=8, joint="curve")
        x, y = pts[-1]
        d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=(196, 50, 40), outline=(120, 30, 24), width=5)
    return anim
