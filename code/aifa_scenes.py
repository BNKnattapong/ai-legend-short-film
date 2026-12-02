"""Scenes for the Ai Fa episode (อ้ายฟ้า ไส้ศึกแห่งหริภุญไชย). Same Lanna-mural style as scenes.py / khamo_scenes.py.
Kings (Mangrai, Yi Ba) are never drawn with faces: silhouettes, curtains, thrones only."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from art import *
from scenes import base_landscape
from khamo_scenes import phan, chedi, rays

BRICK = (176, 112, 74); BRICKD = (130, 80, 54); SHADOW = (40, 30, 36)
AIFA = (58, 66, 92)          # Ai Fa's indigo shirt
ROYAL = (120, 40, 40); WATER = (120, 156, 168); WATERL = (178, 206, 204)
PING_COL = (96, 140, 160)

# ---------- helpers ----------
def city_wall(d, y, h, x0=-40, x1=SW + 40, crack=False, seed=1):
    d.rectangle([x0, y - h, x1, y], fill=BRICK, outline=DARK, width=5)
    rnd = random.Random(seed)
    for r, yy in enumerate(range(int(y - h) + 40, int(y), 40)):
        d.line([(x0, yy), (x1, yy)], fill=BRICKD, width=2)
        for xx in range(x0 + (40 if r % 2 else 0), x1, 80):
            d.line([(xx, yy - 40), (xx, yy)], fill=BRICKD, width=2)
    for xx in range(x0, x1, 90):  # crenellations
        d.rectangle([xx, y - h - 50, xx + 50, y - h], fill=BRICK, outline=DARK, width=4)
    if crack:
        x = SW * 0.55; yy = y - h - 50; pts = [(x, yy)]
        while yy < y:
            x += rnd.uniform(-50, 50); yy += rnd.uniform(40, 90); pts.append((x, min(yy, y)))
        d.line(pts, fill=DARK, width=12, joint="curve")
        d.line(pts, fill=(20, 14, 12), width=5, joint="curve")

def city_gate(d, cx, y, s):
    """Lanna gate tower with tiered roof; returns door rect."""
    d.rectangle([cx - 0.6 * s, y - 0.9 * s, cx + 0.6 * s, y], fill=BRICK, outline=DARK, width=5)
    door = [cx - 0.25 * s, y - 0.62 * s, cx + 0.25 * s, y]
    d.rectangle(door, fill=(36, 26, 22), outline=DARK, width=4)
    d.chord([cx - 0.25 * s, y - 0.82 * s, cx + 0.25 * s, y - 0.42 * s], 180, 360, fill=(36, 26, 22), outline=DARK, width=4)
    for k, (w, hh) in enumerate([(0.75, 0.25), (0.55, 0.22), (0.35, 0.2)]):
        yb = y - 0.9 * s - k * 0.22 * s
        d.polygon([(cx - w * s, yb), (cx + w * s, yb), (cx + w * 0.6 * s, yb - hh * s), (cx - w * 0.6 * s, yb - hh * s)],
                  fill=(150, 70, 50), outline=DARK)
        d.line([(cx - w * s, yb), (cx - w * s - 30, yb - 40)], fill=DARK, width=5)
        d.line([(cx + w * s, yb), (cx + w * s + 30, yb - 40)], fill=DARK, width=5)
    return door

def silhouette(img, x, y, s, sit=False, crown=True, col=SHADOW, a=255, face=1, pose=None):
    """Faceless dark figure (kings). Drawn on its own layer so it can be semi-transparent."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    person(ld, x, y, s, "villager", pose=pose, sit=sit, col=col, noface=True, face=face)
    hy = y - (0.58 if sit else 0.9) * s
    if crown:
        ld.polygon([(x - 0.07 * s, hy - 0.05 * s), (x + 0.07 * s, hy - 0.05 * s), (x, hy - 0.3 * s)], fill=col)
    arr = np.asarray(lay).copy()
    m = arr[..., 3] > 0
    arr[m, :3] = col; arr[m, 3] = a
    lay = Image.fromarray(arr)
    img.paste(lay, (0, 0), lay)

def throne(d, cx, y, s):
    d.rectangle([cx - 0.9 * s, y - 0.12 * s, cx + 0.9 * s, y], fill=GOLD, outline=DARK, width=5)
    d.rectangle([cx - 0.7 * s, y - 0.24 * s, cx + 0.7 * s, y - 0.12 * s], fill=mix(GOLD, CREAM, .3), outline=DARK, width=4)
    d.polygon([(cx - 0.55 * s, y - 0.24 * s), (cx + 0.55 * s, y - 0.24 * s), (cx + 0.45 * s, y - 1.5 * s), (cx, y - 1.9 * s),
               (cx - 0.45 * s, y - 1.5 * s)], fill=ROYAL, outline=DARK)
    d.line([(cx - 0.45 * s, y - 1.5 * s), (cx, y - 1.9 * s), (cx + 0.45 * s, y - 1.5 * s)], fill=GOLD, width=10)

def palace_hall(img, d, floor=1700, curtain=False):
    d.rectangle([0, 0, SW, floor], fill=(110, 46, 36))
    for y in range(140, floor, 170):
        for x in range(70 if (y // 170) % 2 else 155, SW, 170):
            d.polygon([(x, y - 28), (x + 22, y), (x, y + 28), (x - 22, y)], outline=(190, 146, 70), width=3)
    for x in (110, SW - 110):
        d.rectangle([x - 45, 0, x + 45, floor], fill=(80, 30, 24), outline=DARK, width=5)
        d.rectangle([x - 45, floor - 160, x + 45, floor - 120], fill=GOLD, outline=DARK, width=3)
    d.rectangle([0, floor, SW, SH], fill=(150, 112, 70), outline=DARK)
    for k in range(8):
        y = floor + (SH - floor) * (k / 8) ** 1.4
        d.line([(0, y), (SW, y)], fill=(126, 92, 56), width=3)
    if curtain:
        for side in (-1, 1):
            x0 = SW / 2 + side * 120
            pts = [(x0, 0), (SW / 2 + side * (SW / 2 + 40), 0), (SW / 2 + side * (SW / 2 + 40), floor), (x0 + side * 60, floor)]
            d.polygon(pts, fill=(160, 120, 60), outline=DARK)
            for k in range(1, 6):
                xx = lerp(x0, SW / 2 + side * SW / 2, k / 6)
                d.line([(xx, 0), (xx + side * 12 * k, floor)], fill=(124, 88, 40), width=4)

def elephant(d, x, y, s, face=1, col=(120, 116, 112), rider=False):
    """Flat mural elephant standing on y."""
    f = face
    body = [x - 0.55 * s, y - 0.95 * s, x + 0.45 * s, y - 0.35 * s]
    for lx in (-0.42, -0.2, 0.12, 0.32):
        d.rectangle([x + lx * s * f - 0.07 * s, y - 0.5 * s, x + lx * s * f + 0.07 * s, y], fill=col, outline=DARK, width=4)
    d.ellipse(body if f == 1 else [x - 0.45 * s, y - 0.95 * s, x + 0.55 * s, y - 0.35 * s], fill=col, outline=DARK, width=5)
    hx = x + 0.48 * s * f
    d.ellipse([hx - 0.2 * s, y - 1.05 * s, hx + 0.2 * s, y - 0.62 * s], fill=col, outline=DARK, width=5)
    d.ellipse([hx - 0.16 * s - 0.08 * s * f, y - 0.98 * s, hx + 0.02 * s - 0.08 * s * f, y - 0.66 * s], fill=mix(col, DARK, .15), outline=DARK, width=3)
    d.line([(hx + 0.12 * s * f, y - 0.75 * s), (hx + 0.2 * s * f, y - 0.4 * s), (hx + 0.12 * s * f, y - 0.12 * s)], fill=col, width=int(0.1 * s), joint="curve")
    d.line([(hx + 0.12 * s * f, y - 0.62 * s), (hx + 0.26 * s * f, y - 0.6 * s)], fill=WHITE, width=max(4, int(0.03 * s)))
    if rider:
        d.rectangle([x - 0.25 * s, y - 1.1 * s, x + 0.15 * s, y - 0.92 * s], fill=RED, outline=DARK, width=3)

def rice(d, y0, y1, seed, flat=False, col=(96, 140, 70)):
    rnd = random.Random(seed)
    d.rectangle([0, y0, SW, y1], fill=(120, 140, 100))
    for _ in range(900):
        x, y = rnd.uniform(0, SW), rnd.uniform(y0, y1)
        h = lerp(18, 70, (y - y0) / (y1 - y0))
        if flat:
            d.line([(x, y), (x + rnd.choice([-1, 1]) * h, y + h * 0.15)], fill=mix(col, (170, 150, 90), .55), width=3)
        else:
            for a in (-0.3, 0, 0.3):
                d.line([(x, y), (x + a * h, y - h)], fill=mix(col, DGREEN, rnd.random() * .4), width=3)

def rain(img, n=260, seed=1):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(seed)
    for _ in range(n):
        x, y = r.uniform(0, SW), r.uniform(0, SH)
        d.line([(x, y), (x - 18, y + 70)], fill=(220, 226, 230, 120), width=3)
    img.paste(lay, (0, 0), lay)

def half_shadow(img, side=1, a=150):
    w = np.linspace(0, 1, SW)[None, :]
    if side < 0: w = 1 - w
    m = (np.clip((w - 0.45) * 4, 0, 1) * a).astype(np.uint8) * np.ones((SH, 1), np.uint8)
    lay = Image.new("RGB", img.size, (20, 14, 18))
    img.paste(lay, (0, 0), Image.fromarray(m, "L"))

def paper():
    img = new(CREAM, (222, 204, 164)); return img, ImageDraw.Draw(img)

# ---------- scenes ----------
def a_wall(crack=True):
    img = new((70, 72, 90), (150, 130, 104)); d = ImageDraw.Draw(img)
    clouds(d, 300, 501, 3, col=(130, 128, 136))
    chedi(d, 900, 1150, 420); chedi(d, 360, 1180, 260)
    city_wall(d, 1900, 700, crack=crack, seed=502)
    d.rectangle([0, 1900, SW, SH], fill=(120, 100, 76), outline=DARK)
    rnd = random.Random(503)
    for _ in range(14): boulder(d, rnd.uniform(500, 900), rnd.uniform(1930, 2100), rnd.uniform(14, 40), rnd, col=BRICK)
    return finish(img)

def a_gate(mood="dusk"):
    img = new((150, 92, 70), (210, 160, 110)) if mood == "dusk" else new(SKY, SAND)
    d = ImageDraw.Draw(img)
    clouds(d, 280, 511, 3, col=(220, 170, 130))
    city_wall(d, 1600, 420, seed=512)
    city_gate(d, 648, 1600, 640)
    d.rectangle([0, 1600, SW, SH], fill=(150, 120, 86), outline=DARK)
    d.polygon([(470, 1600), (826, 1600), (1100, SH), (200, SH)], fill=(180, 150, 104), outline=DARK)
    silhouette(img, 648, 2120, 760, crown=False, col=(30, 24, 30))
    return finish(img)

def a_sword():
    img = new((90, 76, 70), (140, 116, 90)); d = ImageDraw.Draw(img)
    d.rectangle([0, 1300, SW, SH], fill=(120, 100, 76), outline=DARK)
    rnd = random.Random(521)
    for _ in range(20):
        x, y = rnd.uniform(0, SW), rnd.uniform(1350, SH); d.arc([x - 60, y - 10, x + 60, y + 10], 190, 340, fill=(96, 78, 60), width=3)
    # sword lying diagonally
    d.polygon([(260, 1900), (1000, 1500), (1030, 1530), (290, 1940)], fill=(200, 204, 200), outline=DARK)
    d.line([(275, 1920), (1010, 1515)], fill=(240, 240, 236), width=3)
    d.rectangle([180, 1880, 300, 1990], fill=GOLD, outline=DARK, width=4)
    d.line([(120, 2010), (210, 1950)], fill=BROWN, width=40)
    d.polygon([(380, 1300), (1100, 1180), (1105, 1210), (385, 1330)], fill=BROWN, outline=DARK)  # spear shaft
    d.polygon([(1100, 1170), (1220, 1190), (1105, 1222)], fill=(200, 204, 200), outline=DARK)
    for a_ in range(0, 360, 45):
        d.line([(1000, 1520), (1000 + 50 * math.cos(math.radians(a_)), 1520 + 50 * math.sin(math.radians(a_)))], fill=(250, 246, 220), width=4)
    return finish(img)

def a_offer():
    img = new(); d = ImageDraw.Draw(img); palace_hall(img, d, 1650, curtain=True)
    glow(img, 648, 1000, 420, (255, 210, 130), 110); d = ImageDraw.Draw(img)
    throne(d, 648, 1500, 420)
    silhouette(img, 648, 1380, 640, sit=True, a=235)
    d = ImageDraw.Draw(img)
    L, R = person(d, 560, 2150, 640, "villager", sit=True, pose={"r": (0.42, -0.12), "l": (0.36, -0.1)}, face=1, col=AIFA)
    phan(d, R[0] + 40, R[1] - 30, 90); d.ellipse([R[0] - 20, R[1] - 110, R[0] + 100, R[1] - 30], fill=GOLD, outline=DARK, width=4)
    return finish(img)

def a_portrait(dark=True):
    img = new((60, 54, 66), (100, 84, 74)) if dark else new(SKY, SAND)
    d = ImageDraw.Draw(img)
    ridge(d, 1500, 200, 531, mix(INDIGO, (60, 54, 66), .3))
    L, R = person(d, 648, 2700, 2300, "villager", pose={"l": (-0.14, 0.32), "r": (0.14, 0.32)}, face=1, col=AIFA)
    hy = 2700 - 0.9 * 2300; r = 0.075 * 2300  # head-cloth (ผ้าโพก)
    d.chord([648 - r * 1.08, hy - r * 1.15, 648 + r * 1.08, hy - r * 0.15], 180, 360, fill=(170, 60, 50), outline=DARK, width=6)
    d.polygon([(648 + r, hy - r * 0.6), (648 + r * 1.7, hy - r * 0.2), (648 + r * 1.2, hy - r * 0.05)], fill=(170, 60, 50), outline=DARK)
    half_shadow(img, 1, 170)
    return finish(img)

def a_merchants():
    img, d = base_landscape(541); d = ImageDraw.Draw(img)
    d.rectangle([0, 1250, SW, SH], fill=LGREEN)
    d.polygon([(-50, 2250), (SW + 50, 1500), (SW + 50, 1620), (-50, 2380)], fill=SAND, outline=DARK)
    for x in (900, 1080, 1220): village_house(d, x, 1450, 200)
    city_wall(d, 1420, 120, x0=780, x1=SW + 40, seed=542)
    ys = lambda x: lerp(2300, 1560, x / SW)
    for i, x in enumerate([180, 470, 760]):
        person(d, x, ys(x), 520, "villager", pose={"stride": 0.06, "r": (0.2, 0.05)}, face=1, col=[(150, 90, 60), (110, 90, 70), (160, 110, 60)][i])
    for x in (320, 610):  # pack oxen
        y = ys(x); s = 300
        d.ellipse([x - 0.6 * s, y - 0.75 * s, x + 0.5 * s, y - 0.3 * s], fill=(150, 110, 80), outline=DARK, width=4)
        for lx in (-0.45, -0.25, 0.15, 0.35): d.rectangle([x + lx * s - 12, y - 0.4 * s, x + lx * s + 12, y], fill=(150, 110, 80), outline=DARK, width=3)
        d.ellipse([x + 0.4 * s, y - 0.8 * s, x + 0.75 * s, y - 0.5 * s], fill=(150, 110, 80), outline=DARK, width=4)
        d.rectangle([x - 0.45 * s, y - 0.95 * s, x + 0.3 * s, y - 0.65 * s], fill=(180, 140, 80), outline=DARK, width=4)
    return finish(img)

def a_mangrai():
    img = new(); d = ImageDraw.Draw(img); palace_hall(img, d, 1600, curtain=True)
    glow(img, 648, 900, 380, (240, 190, 120), 80)
    silhouette(img, 648, 1300, 560, sit=True, a=200)
    d = ImageDraw.Draw(img)
    rnd = random.Random(551)
    for _ in range(40):  # pile of silver and gold
        x, y = rnd.gauss(880, 90), rnd.uniform(1820, 1960)
        c = rnd.choice([GOLD, (200, 200, 196), mix(GOLD, CREAM, .3)])
        d.ellipse([x - 34, y - 14, x + 34, y + 14], fill=c, outline=DARK, width=3)
    person(d, 360, 2100, 600, "villager", sit=True, pose={"r": (0.4, -0.05), "l": (0.3, 0.0)}, face=1, col=(150, 90, 60))
    return finish(img)

FANG, HARI = (450, 520), (760, 1720)
def a_map(stage="route"):
    img, d = paper()
    rnd = random.Random(561)
    for k in range(9):  # mountains
        x, y = rnd.uniform(100, 1200), rnd.uniform(300, 2000)
        if math.dist((x, y), HARI) < 260 or math.dist((x, y), FANG) < 200: continue
        d.polygon([(x - 70, y + 40), (x, y - 60), (x + 70, y + 40)], fill=(170, 160, 120), outline=DARK)
    d.line([(560, 200), (620, 700), (560, 1200), (700, 1700), (720, SH)], fill=PING_COL, width=14, joint="curve")
    d.ellipse([FANG[0] - 36, FANG[1] - 36, FANG[0] + 36, FANG[1] + 36], fill=GOLD, outline=DARK, width=5)
    x, y = HARI
    d.rectangle([x - 150, y - 120, x + 150, y + 120], fill=(206, 170, 120), outline=DARK, width=14)
    d.rectangle([x - 150, y - 120, x + 150, y + 120], outline=BRICK, width=6)
    chedi(d, x, y + 60, 120)
    return finish(img)

def map_route_anim():
    pts = [FANG, (520, 900), (650, 1300), (HARI[0], HARI[1] - 140)]
    def anim(img, u, D):
        k = min(1, max(0, (u - 0.1) / 0.6)); d = ImageDraw.Draw(img)
        n = 40; curve = []
        for i in range(n + 1):
            t = i / n * k * (len(pts) - 1); j = min(int(t), len(pts) - 2); f = t - j
            curve.append((lerp(pts[j][0], pts[j + 1][0], f), lerp(pts[j][1], pts[j + 1][1], f)))
        d.line(curve, fill=(120, 30, 24), width=14, joint="curve"); d.line(curve, fill=(196, 50, 40), width=8, joint="curve")
        if u > 0.72:  # blocked: X at the wall
            cx, cy = HARI[0], HARI[1] - 170
            d.line([(cx - 50, cy - 50), (cx + 50, cy + 50)], fill=(150, 30, 24), width=16)
            d.line([(cx + 50, cy - 50), (cx - 50, cy + 50)], fill=(150, 30, 24), width=16)
    return anim

def a_night_leave():
    img = new((30, 34, 56), (70, 70, 90)); d = ImageDraw.Draw(img)
    d.ellipse([900, 300, 1060, 460], fill=(236, 226, 190), outline=DARK, width=3)
    r = random.Random(571)
    for _ in range(60):
        x, y = r.uniform(0, SW), r.uniform(0, 1000); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=CREAM)
    ridge(d, 1300, 220, 572, (50, 56, 76))
    d.rectangle([0, 1500, SW, SH], fill=(60, 62, 70), outline=DARK)
    for x in (180, 1080):  # tents with fire
        d.polygon([(x - 160, 1650), (x, 1420), (x + 160, 1650)], fill=(110, 90, 70), outline=DARK)
        flame(d, x + 200, 1700, 60)
    glow(img, 380, 1700, 200, (255, 170, 80), 90); d = ImageDraw.Draw(img)
    L, R = person(d, 700, 2150, 760, "villager", pose={"stride": 0.08, "r": (0.16, 0.3)}, face=-1, col=AIFA)
    d.ellipse([R[0] - 60, R[1] - 10, R[0] + 60, R[1] + 120], fill=(150, 110, 70), outline=DARK, width=4)  # bag
    return finish(img)

def a_court_bow():
    img = new(); d = ImageDraw.Draw(img); palace_hall(img, d, 1550)
    throne(d, 648, 1450, 380)
    glow(img, 648, 1000, 300, (255, 220, 150), 90)
    silhouette(img, 648, 1330, 600, sit=True, a=240)
    d = ImageDraw.Draw(img)
    x, y = 520, 2050  # prostrating figure (กราบ)
    d.ellipse([x - 260, y - 140, x + 120, y + 20], fill=AIFA, outline=DARK, width=5)
    d.ellipse([x + 90, y - 110, x + 200, y], fill=SKIN, outline=DARK, width=5)
    d.chord([x + 90, y - 120, x + 200, y - 40], 180, 360, fill=(40, 30, 24))
    d.line([(x + 110, y - 20), (x + 300, y + 10)], fill=SKIN, width=30)
    for xx in (180, 1100): person(d, xx, 2000, 520, "villager", sit=True, face=1 if xx < 600 else -1, col=(130, 60, 50), pose={"r": (0.15, 0.25), "l": (-0.1, 0.25)})
    return finish(img)

def a_beside():
    img = new(); d = ImageDraw.Draw(img); palace_hall(img, d, 1700)
    throne(d, 500, 1600, 420)
    silhouette(img, 500, 1480, 640, sit=True, a=240)
    d = ImageDraw.Draw(img)
    L, R = person(d, 960, 1980, 900, "villager", pose={"r": (0.25, 0.1), "l": (-0.1, 0.3)}, face=-1, col=AIFA)
    d.rectangle([R[0] - 10, R[1] - 160, R[0] + 160, R[1] - 120], fill=CREAM, outline=DARK, width=4)  # palm-leaf book
    for k in range(3): d.line([(R[0] + 10, R[1] - 150 + k * 10), (R[0] + 140, R[1] - 150 + k * 10)], fill=BROWN, width=2)
    return finish(img)

def a_office():
    img = new((214, 206, 190), (190, 180, 160)); d = ImageDraw.Draw(img)
    d.rectangle([90, 250, 1200, 900], fill=(170, 196, 206), outline=DARK, width=8)
    for k in range(7):
        x = 140 + k * 150; h = 200 + (k * 97) % 380
        d.rectangle([x, 900 - h, x + 110, 900], fill=(140, 150, 160), outline=DARK, width=3)
    d.line([(645, 250), (645, 900)], fill=DARK, width=8)
    d.rectangle([0, 1500, SW, SH], fill=(160, 140, 110), outline=DARK)
    d.rectangle([100, 1400, 1200, 1480], fill=(140, 100, 70), outline=DARK, width=5)
    d.rectangle([700, 1100, 1100, 1400], fill=(60, 64, 70), outline=DARK, width=6)
    d.rectangle([730, 1130, 1070, 1370], fill=(120, 170, 190))
    for k in range(4): d.line([(760, 1170 + k * 50), (1030, 1170 + k * 50)], fill=CREAM, width=8)
    L, R = person(d, 380, 2150, 900, "modern", sit=False, pose={"r": (0.3, -0.05), "l": (0.2, -0.02)}, face=1, col=(70, 90, 120))
    d.rectangle([R[0] - 30, R[1] - 120, R[0] + 40, R[1] + 10], fill=(40, 40, 46), outline=DARK, width=4)
    d.rectangle([R[0] - 20, R[1] - 108, R[0] + 30, R[1] - 4], fill=(150, 210, 230))
    # "send" arrow
    d.line([(R[0] + 80, R[1] - 100), (650, 1000)], fill=(196, 50, 40), width=10)
    d.polygon([(650, 1000), (690, 1040), (630, 1060)], fill=(196, 50, 40))
    return finish(img)

def a_candle():
    img = new((30, 22, 24), (60, 40, 34)); d = ImageDraw.Draw(img)
    d.rectangle([0, 1750, SW, SH], fill=(70, 48, 36), outline=DARK)
    person(d, 600, 2900, 2400, "villager", pose={"l": (-0.14, 0.32), "r": (0.14, 0.32)}, face=1, col=AIFA)
    hy = 2900 - 0.9 * 2400; r = 0.075 * 2400
    d.chord([600 - r * 1.08, hy - r * 1.15, 600 + r * 1.08, hy - r * 0.15], 180, 360, fill=(170, 60, 50), outline=DARK, width=6)
    d.arc([600 + r * 0.05, hy + r * 0.35, 600 + r * 0.65, hy + r * 0.65], 10, 120, fill=DARK, width=8)  # smirk
    d.rectangle([1000, 1550, 1050, 1760], fill=CREAM, outline=DARK, width=3)
    flame(d, 1025, 1550, 60)
    glow(img, 1025, 1500, 420, (255, 170, 80), 120)
    half_shadow(img, -1, 190)
    return finish(img)

def a_dig():
    img = new((226, 170, 96), (230, 200, 140)); d = ImageDraw.Draw(img)
    rays(d, 980, 420, 520, (236, 196, 120), 10, 6)
    d.ellipse([840, 280, 1120, 560], fill=(246, 200, 96), outline=DARK, width=5)
    d.rectangle([0, 1250, SW, SH], fill=(196, 160, 104), outline=DARK)
    d.polygon([(500, 1250), (800, 1250), (1150, SH), (150, SH)], fill=(140, 108, 70), outline=DARK)  # trench
    d.polygon([(560, 1250), (740, 1250), (950, SH), (350, SH)], fill=(110, 84, 56))
    for i, (x, y, s) in enumerate([(300, 1750, 520), (820, 1650, 460), (520, 2150, 640), (1080, 2100, 600), (640, 1400, 300)]):
        L, R = person(d, x, y, s, "villager", pose={"r": (0.3, -0.1), "l": (0.25, -0.05), "stride": 0.06}, face=1 if x < 648 else -1)
        tip = (R[0] + (0.25 if x < 648 else -0.25) * s, R[1] + 0.35 * s)
        d.line([(R[0], R[1] - 0.15 * s), tip], fill=BROWN, width=max(5, int(s * 0.02)))
        d.polygon([(tip[0] - 0.05 * s, tip[1]), (tip[0] + 0.05 * s, tip[1]), (tip[0], tip[1] + 0.08 * s)], fill=(150, 150, 150), outline=DARK)
    person(d, 120, 1500, 420, "villager", pose={"r": (0.3, -0.2)}, face=1, col=AIFA)  # overseer
    return finish(img)

PING_PTS = [(260, 200), (330, 700), (250, 1300), (340, 1900), (300, SH)]
KUANG_PTS = [(1050, 200), (980, 800), (1060, 1400), (990, 2000), (1030, SH)]
CANAL = [(300, 820), (520, 900), (700, 1000), (860, 1120), (1000, 1250)]
def a_canal_map():
    img, d = paper()
    d.line(PING_PTS, fill=PING_COL, width=36, joint="curve"); d.line(KUANG_PTS, fill=PING_COL, width=26, joint="curve")
    rice_r = random.Random(581)
    for _ in range(30):
        x, y = rice_r.uniform(420, 900), rice_r.uniform(1300, 2200)
        d.rectangle([x - 40, y - 25, x + 40, y + 25], fill=(170, 176, 110), outline=mix((170, 176, 110), DARK, .4), width=2)
    x, y = 650, 1750; d.rectangle([x - 110, y - 90, x + 110, y + 90], outline=BRICK, width=10); chedi(d, x, y + 50, 90)
    return finish(img)

def canal_anim():
    def anim(img, u, D):
        k = min(1, max(0, (u - 0.1) / 0.65)); d = ImageDraw.Draw(img)
        n = 30; c = []
        for i in range(n + 1):
            t = i / n * k * (len(CANAL) - 1); j = min(int(t), len(CANAL) - 2); f = t - j
            c.append((lerp(CANAL[j][0], CANAL[j + 1][0], f), lerp(CANAL[j][1], CANAL[j + 1][1], f)))
        d.line(c, fill=(120, 30, 24), width=22, joint="curve"); d.line(c, fill=(196, 50, 40), width=12, joint="curve")
    return anim

def a_logs():
    img = new((120, 126, 134), (170, 170, 150)); d = ImageDraw.Draw(img)
    clouds(d, 260, 591, 4, col=(150, 150, 156))
    ridge(d, 1000, 200, 592, mix(INDIGO, SKY, .4))
    rice(d, 1100, SH, 593)
    d.polygon([(0, 1900), (SW, 1500), (SW, 1640), (0, 2080)], fill=(130, 110, 80))  # trampled track
    elephant(d, 760, 1750, 620, face=1, col=(116, 112, 110))
    d.line([(560, 1300), (260, 1600)], fill=BROWN, width=8)
    d.polygon([(-60, 1560), (300, 1540), (330, 1660), (-60, 1700)], fill=BROWN, outline=DARK)  # log
    d.ellipse([280, 1530, 350, 1670], fill=(170, 130, 80), outline=DARK, width=4)
    person(d, 1080, 1900, 440, "villager", pose={"r": (-0.1, -0.2), "stride": 0.04}, face=-1, col=AIFA)
    rain(img, 300, 594)
    return finish(img)

def a_ruined():
    img = new((140, 140, 146), (180, 174, 150)); d = ImageDraw.Draw(img)
    ridge(d, 1000, 180, 601, mix(INDIGO, SKY, .5))
    rice(d, 1100, SH, 602, flat=True)
    L, R = person(d, 648, 2050, 720, "villager", sit=True, pose={"l": (-0.05, -0.32), "r": (0.05, -0.32)}, face=1)
    rain(img, 160, 603)
    return finish(img)

def a_gate_blocked():
    img = new(SKY, SAND); d = ImageDraw.Draw(img)
    city_wall(d, 1500, 500, seed=611)
    door = city_gate(d, 648, 1500, 560)
    d.rectangle([0, 1500, SW, SH], fill=(170, 146, 104), outline=DARK)
    for x, f in ((470, 1), (826, -1)):
        L, R = person(d, x, 1700, 560, "villager", pose={"r": (0.25 * f, -0.1) if f > 0 else (0.15, 0.3), "l": (-0.25, -0.1) if f < 0 else (-0.15, 0.3)}, face=f, col=ROYAL)
    d.line([(400, 1150), (900, 1550)], fill=BROWN, width=12); d.line([(896, 1150), (396, 1550)], fill=BROWN, width=12)
    for x, y in ((400, 1150), (896, 1150)): d.polygon([(x - 20, y + 20), (x, y - 50), (x + 20, y + 20)], fill=(200, 200, 196), outline=DARK)
    for i, x in enumerate([200, 450, 760, 1050]):
        person(d, x, 2250, 560, "villager", pose={"r": (0.2, -0.25)} if i % 2 else {"l": (-0.1, -0.3)}, face=1 if x < 648 else -1,
               col=[(150, 90, 60), (110, 90, 70), (160, 110, 60), (130, 70, 60)][i])
    return finish(img)

def a_point():
    img = new(SKY, SAND); d = ImageDraw.Draw(img)
    clouds(d, 260, 621, 3)
    d.rectangle([700, 600, 1240, 1300], fill=BRICK, outline=DARK, width=5)  # palace far right
    d.polygon([(660, 600), (1280, 600), (1100, 360), (840, 360)], fill=(150, 70, 50), outline=DARK)
    chedi(d, 970, 360, 200)
    d.rectangle([0, 1300, SW, SH], fill=(170, 150, 108), outline=DARK)
    L, R = person(d, 380, 2000, 860, "villager", pose={"r": (0.5, -0.3), "l": (-0.1, 0.3)}, face=1, col=AIFA)
    for i, (x, y, s) in enumerate([(780, 2100, 520), (1000, 2200, 560), (1180, 2050, 480)]):
        person(d, x, y, s, "villager", face=1, col=[(150, 90, 60), (110, 90, 70), (160, 110, 60)][i])
    return finish(img)

def a_angry():
    img = new((150, 60, 44), (210, 130, 80)); d = ImageDraw.Draw(img)
    d.polygon([(0, 1300), (400, 900), (900, 950), (SW, 1250), (SW, SH), (0, SH)], fill=(120, 90, 60), outline=DARK)
    d.rectangle([480, 560, 820, 950], fill=BRICK, outline=DARK, width=5)
    d.polygon([(440, 560), (860, 560), (760, 380), (540, 380)], fill=(130, 50, 40), outline=DARK)
    for i, (x, y, s) in enumerate([(140, 2150, 620), (400, 2250, 720), (700, 2200, 680), (980, 2260, 700), (1180, 2120, 600),
                                   (280, 1850, 460), (580, 1820, 440), (860, 1850, 460), (1100, 1800, 420)]):
        person(d, x, y, s, "villager", pose={"r": (0.2, -0.35), "l": (-0.15, 0.2)}, face=1 if x < 648 else -1,
               col=[(150, 90, 60), (110, 90, 70), (160, 110, 60), (130, 70, 60)][i % 4])
    return finish(img)

def a_scrolls():
    img = new((110, 70, 50), (90, 56, 40)); d = ImageDraw.Draw(img)
    d.rectangle([0, 1200, SW, SH], fill=(130, 90, 60), outline=DARK)
    for cx in (380, 920):
        for k in range(6):
            y = 900 + k * 22
            d.rectangle([cx - 230, y, cx + 230, y + 30], fill=mix(CREAM, (200, 170, 110), k / 6), outline=DARK, width=3)
        d.line([(cx - 200, 1040), (cx - 200, 880)], fill=RED, width=8); d.line([(cx + 200, 1040), (cx + 200, 880)], fill=RED, width=8)
    glow(img, 648, 950, 420, (255, 210, 140), 90)
    return finish(img)

def a_army():
    img = new((150, 120, 100), (200, 170, 120)); d = ImageDraw.Draw(img)
    clouds(d, 280, 631, 3, col=(200, 170, 140))
    d.polygon([(-50, 1500), (500, 1150), (1000, 1200), (SW + 50, 1450), (SW + 50, SH), (-50, SH)], fill=(120, 110, 76), outline=DARK)
    for i, x in enumerate(range(80, SW, 150)):
        y = 1300 + abs(x - 600) * 0.25
        if i % 3 == 1: elephant(d, x, y + 30, 260, face=1, col=(90, 86, 90), rider=True)
        else:
            person(d, x, y, 280, "villager", pose={"r": (0.15, -0.3)}, face=1, col=(60, 50, 50))
            d.line([(x + 40, y - 330), (x + 40, y - 200)], fill=BROWN, width=5)
            d.polygon([(x + 40, y - 330), (x + 130, y - 310), (x + 40, y - 280)], fill=RED, outline=DARK)
    d.rectangle([0, 1650, SW, SH], fill=(140, 124, 86))
    mist(img, 1600, 200, 100, (210, 180, 130))
    return finish(img)

def a_idle():
    img = new((150, 140, 130), (190, 170, 140)); d = ImageDraw.Draw(img)
    city_wall(d, 1300, 400, seed=641)
    d.rectangle([0, 1300, SW, SH], fill=(160, 140, 100), outline=DARK)
    for k in range(7):  # pile of swords
        a = math.radians(-20 + k * 7); x, y = 900, 2050
        d.line([(x - 240 * math.cos(a), y - 240 * math.sin(a) - k * 12), (x + 240 * math.cos(a), y + 240 * math.sin(a) - k * 12)], fill=(190, 190, 186), width=12)
    for i, (x, y, s) in enumerate([(200, 2000, 600), (480, 1850, 520), (1080, 1750, 480), (380, 2250, 640)]):
        person(d, x, y, s, "villager", sit=True, pose={"r": (0.1, 0.3), "l": (-0.1, 0.3)}, face=1 if x < 648 else -1,
               col=[(150, 90, 60), (110, 90, 70), (160, 110, 60), (130, 70, 60)][i])
    return finish(img)

CITY = (648, 1000)
def a_battle_map():
    img, d = paper()
    x, y = CITY
    d.rectangle([x - 260, y - 220, x + 260, y + 220], fill=(206, 170, 120), outline=DARK, width=16)
    d.rectangle([x - 260, y - 220, x + 260, y + 220], outline=BRICK, width=7)
    chedi(d, x, y + 100, 200)
    d.line([(PING_PTS[0][0] - 100, 0), (200, 1300), (180, SH)], fill=PING_COL, width=30, joint="curve")
    d.text((x - 120, y - 330), "", fill=DARK)
    return finish(img)

def battle_anim(stage):
    def arrow(d, pts, k, col):
        n = 30; c = []
        for i in range(n + 1):
            t = i / n * k * (len(pts) - 1); j = min(int(t), len(pts) - 2); f = t - j
            c.append((lerp(pts[j][0], pts[j + 1][0], f), lerp(pts[j][1], pts[j + 1][1], f)))
        d.line(c, fill=DARK, width=30, joint="curve"); d.line(c, fill=col, width=20, joint="curve")
        if k > 0.05:
            (x0, y0), (x1, y1) = c[-2], c[-1]; a = math.atan2(y1 - y0, x1 - x0)
            tip = (x1 + 40 * math.cos(a), y1 + 40 * math.sin(a))
            d.polygon([tip, (x1 + 34 * math.cos(a + 2.2), y1 + 34 * math.sin(a + 2.2)), (x1 + 34 * math.cos(a - 2.2), y1 + 34 * math.sin(a - 2.2))], fill=col, outline=DARK)
    front = [(CITY[0], CITY[1] - 240), (CITY[0] - 40, 600), (CITY[0], 360)]
    back = [(1150, 2100), (1220, 1700), (1100, 1450), (CITY[0] + 80, CITY[1] + 260)]
    def anim(img, u, D):
        d = ImageDraw.Draw(img)
        # enemy (Mangrai) bait at top
        for k in range(5): d.polygon([(450 + k * 90, 300), (490 + k * 90, 230), (530 + k * 90, 300)], fill=(196, 50, 40), outline=DARK)
        if stage == 0: arrow(d, front, min(1, max(0, (u - 0.1) / 0.6)), (80, 120, 170))
        else:
            arrow(d, front, 1, (80, 120, 170))
            arrow(d, back, min(1, max(0, (u - 0.05) / 0.55)), (196, 50, 40))
    return anim

def a_burn():
    img = new((90, 30, 24), (190, 90, 50)); d = ImageDraw.Draw(img)
    city_wall(d, 1700, 380, crack=True, seed=651)
    for x in (300, 650, 1000):
        d.polygon([(x - 150, 1320), (x, 1100), (x + 150, 1320)], fill=(70, 40, 30), outline=DARK)
    chedi(d, 648, 1120, 300, col=(150, 110, 50))
    rnd = random.Random(652)
    for _ in range(12): flame(d, rnd.uniform(60, SW - 60), rnd.uniform(1300, 1330), rnd.uniform(60, 130))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for _ in range(40):
        x, y, r = rnd.uniform(0, SW), rnd.uniform(300, 1200), rnd.uniform(60, 160)
        ld.ellipse([x - r, y - r, x + r, y + r], fill=(40, 30, 30, 90))
    lay = lay.filter(ImageFilter.GaussianBlur(20)); img.paste(lay, (0, 0), lay); d = ImageDraw.Draw(img)
    d.rectangle([0, 1700, SW, SH], fill=(90, 60, 44), outline=DARK)
    glow(img, 648, 1350, 520, (255, 140, 60), 110)
    return finish(img)

def a_flee():
    img = new((36, 40, 64), (80, 76, 92)); d = ImageDraw.Draw(img)
    d.ellipse([160, 300, 300, 440], fill=(226, 220, 190), outline=DARK, width=3)
    ridge(d, 1100, 240, 661, (54, 60, 80)); ridge(d, 1350, 160, 662, (70, 74, 84), trees=(mix(GREEN, (40, 40, 60), .5), 3, 14))
    d.rectangle([0, 1450, SW, SH], fill=(70, 70, 76))
    d.polygon([(-50, 2300), (SW + 50, 1500), (SW + 50, 1600), (-50, 2440)], fill=(110, 104, 96), outline=DARK)
    ys = lambda x: lerp(2340, 1560, x / SW)
    for x in (300, 520, 900): person(d, x, ys(x), 380, "villager", pose={"stride": 0.07}, face=-1, col=(60, 50, 60))
    elephant(d, 720, ys(720) + 10, 380, face=-1, col=(80, 78, 84), rider=True)
    silhouette(img, 720, ys(720) - 300, 260, sit=True, a=255, col=(28, 22, 26))
    flame(d, 1180, ys(1180) - 120, 40)
    return finish(img)

def a_rule():
    img = new(); d = ImageDraw.Draw(img); palace_hall(img, d, 1650)
    d.rectangle([300, 1500, 1000, 1650], fill=GOLD, outline=DARK, width=5)
    L, R = person(d, 650, 1520, 900, "villager", sit=True, pose={"r": (0.3, 0.05), "l": (-0.2, 0.2)}, face=1, col=AIFA)
    hy = 1520 - 0.58 * 900; r = 0.075 * 900
    d.chord([650 - r * 1.08, hy - r * 1.15, 650 + r * 1.08, hy - r * 0.15], 180, 360, fill=(170, 60, 50), outline=DARK, width=5)
    phan(d, R[0] + 60, R[1] - 20, 80)
    glow(img, 650, 1000, 360, (255, 210, 140), 80)
    half_shadow(img, 1, 140)
    return finish(img)

def a_chiangmai(close=False):
    img = new((214, 180, 130), (226, 204, 160)); d = ImageDraw.Draw(img)
    d.ellipse([960, 380, 1120, 540], fill=(246, 210, 130), outline=DARK, width=3)
    hooked = [(0, 1000), (300, 650), (520, 520), (760, 620), (1000, 760), (SW, 900), (SW, 1200), (0, 1200)]
    d.polygon(hooked, fill=mix(GREEN, SKY, .2), outline=DARK)  # Doi Suthep range
    chedi(d, 520, 560, 70)
    mist(img, 1100, 160); d = ImageDraw.Draw(img)
    d.rectangle([0, 1150, SW, SH], fill=LGREEN)
    if close:
        y0, y1, x0, x1 = 1300, 2250, 140, 1160
    else:
        y0, y1, x0, x1 = 1450, 2050, 300, 1000
    d.rectangle([x0 - 40, y0 - 40, x1 + 40, y1 + 40], fill=WATER, outline=DARK, width=4)  # moat
    d.rectangle([x0, y0, x1, y1], fill=(196, 176, 130), outline=DARK, width=14)
    d.rectangle([x0, y0, x1, y1], outline=BRICK, width=6)
    for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        d.rectangle([x - 34, y - 34, x + 34, y + 34], fill=BRICK, outline=DARK, width=4)
    for k in range(6):
        village_house(d, lerp(x0 + 120, x1 - 120, (k % 3) / 2), lerp(y0 + 200, y1 - 60, k // 3), 120 if not close else 180)
    chedi(d, (x0 + x1) / 2, (y0 + y1) / 2 + 60, 160 if not close else 260)
    d.line([(SW - 80, 1150), (SW - 160, 1700), (SW - 60, SH)], fill=PING_COL, width=40, joint="curve")
    return finish(img)

def a_canal_today():
    img = new((220, 150, 96), (232, 200, 140)); d = ImageDraw.Draw(img)
    d.ellipse([200, 480, 380, 660], fill=(246, 196, 110), outline=DARK, width=3)
    ridge(d, 1000, 200, 671, mix(INDIGO, (220, 150, 96), .4))
    rice(d, 1050, SH, 672)
    pl, pr = [], []
    for i in range(30):
        t = i / 29; y = lerp(1050, SH, t); x = 648 + math.sin(t * 3.0) * 140; w = lerp(20, 170, t)
        pl.append((x - w, y)); pr.append((x + w, y))
    d.polygon(pl + pr[::-1], fill=WATER, outline=DARK); d.line(pl, fill=DARK, width=4); d.line(pr, fill=DARK, width=4)
    for i in range(6, 30, 5):
        x = (pl[i][0] + pr[i][0]) / 2; y = pl[i][1]; w = (pr[i][0] - pl[i][0]) * 0.3
        d.arc([x - w, y - 8, x + w, y + 8], 200, 340, fill=WATERL, width=4)
    for x, y in ((1050, 1500), (1150, 1250)):  # modern power poles
        d.line([(x, y), (x, y - 420)], fill=(90, 90, 90), width=10); d.line([(x - 60, y - 380), (x + 60, y - 380)], fill=(90, 90, 90), width=8)
    d.line([(990, 1120), (1090, 870)], fill=DARK, width=2)
    person(d, 300, 2150, 520, "villager", pose={"r": (0.2, 0.1)}, face=1, col=(90, 110, 90))
    return finish(img)

def a_back():
    img = new((200, 110, 70), (230, 180, 120)); d = ImageDraw.Draw(img)
    d.ellipse([560, 640, 740, 820], fill=(246, 190, 100), outline=DARK, width=3)
    city_wall(d, 1350, 220, seed=681)
    for x in (300, 640, 980): chedi(d, x, 1130, 260 if x == 640 else 160)
    d.rectangle([0, 1350, SW, SH], fill=(150, 110, 70), outline=DARK)
    person(d, 648, 2600, 1700, "villager", pose={"l": (-0.14, 0.32), "r": (0.14, 0.32)}, face=1, col=AIFA, noface=True)
    hy = 2600 - 0.9 * 1700; r = 0.075 * 1700
    d.ellipse([648 - r, hy - r, 648 + r, hy + r * 1.05], fill=(40, 30, 24), outline=DARK, width=5)  # back of head
    d.chord([648 - r * 1.08, hy - r * 1.15, 648 + r * 1.08, hy - r * 0.15], 180, 360, fill=(170, 60, 50), outline=DARK, width=6)
    return finish(img)

def a_title():
    img = new((200, 120, 72), (232, 190, 128)); d = ImageDraw.Draw(img)
    d.ellipse([920, 520, 1120, 720], fill=(244, 188, 96), outline=DARK, width=3)
    clouds(d, 300, 691, 4, col=(236, 190, 140))
    ridge(d, 1250, 220, 692, mix(INDIGO, (200, 120, 72), .45))
    mist(img, 1300, 160); d = ImageDraw.Draw(img)
    chedi(d, 648, 1750, 820)
    glow(img, 648, 1100, 360, (255, 220, 150), 110); d = ImageDraw.Draw(img)
    city_wall(d, 1950, 200, seed=693)
    d.rectangle([0, 1950, SW, SH], fill=(150, 112, 70), outline=DARK)
    fields(d, 2050, SH, 694)
    return finish(img)
