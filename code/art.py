"""Lanna-mural-style procedural illustrations for the Doi Ngum clip."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SW, SH = 1296, 2304  # scene canvas (1.2x of 1080x1920) for Ken Burns room

OCHRE = (196, 160, 98); SAND = (216, 190, 136); CREAM = (234, 216, 174)
DGREEN = (66, 84, 58); GREEN = (104, 118, 74); LGREEN = (146, 150, 96)
INDIGO = (64, 78, 100); SKY = (160, 168, 160); BROWN = (100, 68, 44)
DARK = (46, 32, 22); RED = (156, 54, 36); GOLD = (210, 164, 62)
SKIN = (204, 148, 98); ROCK = (150, 138, 112); ROCKD = (112, 100, 80)
SAFFRON = (196, 112, 44); WHITE = (238, 230, 210)

def lerp(a, b, t): return a + (b - a) * t
def mix(c1, c2, t): return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))

def new(c1=SKY, c2=SAND):
    a = np.linspace(0, 1, SH)[:, None, None]
    arr = (np.array(c1) * (1 - a) + np.array(c2) * a) * np.ones((1, SW, 1))
    return Image.fromarray(arr.astype(np.uint8), "RGB")

def ow(s=1.0): return max(2, int(4 * s))

# ---------- landscape ----------
def ridge(d, base, amp, seed, color, trees=None, step=6, x0=0, x1=SW):
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    fr = [rnd.uniform(0.003, 0.006), rnd.uniform(0.008, 0.014), rnd.uniform(0.02, 0.03), rnd.uniform(0.05, 0.07)]
    w = [1.0, 0.45, 0.18, 0.06]
    pts = []
    for x in range(x0 - 20, x1 + 40, step):
        y = base - amp * (0.55 + 0.45 * sum(wi * math.sin(fi * x + p) for wi, fi, p in zip(w, fr, ph)) / 1.7)
        pts.append((x, y))
    d.polygon(pts + [(x1 + 40, SH + 10), (x0 - 20, SH + 10)], fill=color)
    d.line(pts, fill=mix(color, DARK, 0.35), width=3)
    if trees:
        tc, density, size = trees
        for (x, y) in pts[::max(1, int(density))]:
            r = size * rnd.uniform(0.7, 1.2)
            d.ellipse([x - r, y - r * 1.1, x + r, y + r * 0.9], fill=tc, outline=mix(tc, DARK, 0.4), width=2)
    return pts

def tree(d, x, y, s, rnd, kind="round", col=None):
    col = col or rnd.choice([DGREEN, GREEN, (84, 100, 64)])
    d.line([(x, y), (x, y - 70 * s)], fill=BROWN, width=max(3, int(9 * s)))
    if kind == "palm":
        for a in range(0, 360, 40):
            ex = x + math.cos(math.radians(a)) * 60 * s; ey = y - 120 * s + math.sin(math.radians(a)) * 30 * s
            d.line([(x, y - 120 * s), (ex, ey)], fill=col, width=max(3, int(10 * s)))
        d.line([(x, y), (x, y - 120 * s)], fill=BROWN, width=max(3, int(8 * s)))
        return
    for i in range(7):
        cx = x + rnd.uniform(-45, 45) * s; cy = y - 90 * s - rnd.uniform(0, 70) * s; r = rnd.uniform(28, 44) * s
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=mix(col, DARK, 0.45), width=ow(s * 0.6))
        # leaf dots
        for _ in range(3):
            px = cx + rnd.uniform(-r, r) * 0.6; py = cy + rnd.uniform(-r, r) * 0.6
            d.ellipse([px - 4 * s, py - 4 * s, px + 4 * s, py + 4 * s], fill=mix(col, CREAM, 0.25))

def forest(d, y0, y1, n, seed, s=1.0):
    rnd = random.Random(seed)
    items = sorted([(rnd.uniform(y0, y1), rnd.uniform(-50, SW + 50)) for _ in range(n)])
    for y, x in items:
        tree(d, x, y, s * (0.6 + 0.6 * (y - y0) / max(1, y1 - y0)), rnd, rnd.choice(["round", "round", "palm"]))

def clouds(d, y, seed, n=4, col=CREAM, s=1.0):
    rnd = random.Random(seed)
    for i in range(n):
        cx = rnd.uniform(0, SW); cy = y + rnd.uniform(-80, 80)
        w = rnd.uniform(220, 380) * s
        k = 6
        for j in range(k):
            px = cx - w / 2 + j * w / (k - 1); r = (40 + 30 * math.sin(j / (k - 1) * math.pi)) * s
            d.ellipse([px - r, cy - r, px + r, cy + r * 0.6], fill=col, outline=mix(col, DARK, 0.3), width=3)
            # curl
            d.arc([px - r * 0.5, cy - r * 0.6, px + r * 0.3, cy + r * 0.1], 180, 360, fill=mix(col, DARK, 0.3), width=2)
        d.rectangle([cx - w / 2, cy, cx + w / 2, cy + 18 * s], fill=col)

def mist(img, y, h, alpha=120, col=(240, 228, 200)):
    lay = Image.new("RGBA", img.size, col + (0,))
    d = ImageDraw.Draw(lay)
    rnd = random.Random(int(y))
    for i in range(10):
        cx = rnd.uniform(-100, SW + 100); w = rnd.uniform(300, 700)
        d.ellipse([cx - w / 2, y - h / 2 + rnd.uniform(-h / 3, h / 3), cx + w / 2, y + h / 2], fill=col + (alpha,))
    lay = lay.filter(ImageFilter.GaussianBlur(30))
    img.paste(lay, (0, 0), lay)

PEAK = [(-0.95, 0), (-0.7, -0.3), (-0.5, -0.5), (-0.32, -0.78), (-0.12, -0.96), (0.1, -1.0), (0.3, -0.95),
        (0.42, -0.84), (0.4, -0.76), (0.28, -0.72), (0.2, -0.66), (0.17, -0.56), (0.24, -0.44), (0.45, -0.28),
        (0.75, -0.12), (1.05, 0)]

def peak_pts(cx, base, h, w=None):
    w = w or h * 0.9
    return [(cx + px * w, base + py * h) for px, py in PEAK]

def hooked_peak(d, cx, base, h, seed=3, cave="none", trees=True, w=None):
    """The 'ngum' (bowing) peak. cave: none|open|glow|sealed. Returns cave centre."""
    w = w or h * 0.9
    pts = peak_pts(cx, base, h, w)
    d.polygon(pts, fill=ROCK, outline=DARK)
    d.line(pts, fill=DARK, width=5)
    rnd = random.Random(seed)
    # strata
    for i in range(14):
        y = base - h * rnd.uniform(0.15, 0.95)
        x = cx + w * rnd.uniform(-0.45, 0.15)
        d.arc([x - 90, y - 20, x + 90, y + 20], 190, 340, fill=ROCKD, width=3)
    # shadow under the overhang
    d.polygon([(cx + 0.4 * w, base - 0.76 * h), (cx + 0.28 * w, base - 0.72 * h), (cx + 0.2 * w, base - 0.66 * h),
               (cx + 0.17 * w, base - 0.56 * h), (cx + 0.24 * w, base - 0.44 * h), (cx + 0.1 * w, base - 0.6 * h)],
              fill=ROCKD)
    cc = (cx + 0.08 * w, base - 0.6 * h)
    cr = 0.07 * h
    if cave in ("open", "glow"):
        d.chord([cc[0] - cr, cc[1] - cr * 1.2, cc[0] + cr, cc[1] + cr * 1.2], 180, 360, fill=(30, 22, 16), outline=DARK, width=4)
        d.rectangle([cc[0] - cr, cc[1], cc[0] + cr, cc[1] + cr * 0.35], fill=(30, 22, 16))
        if cave == "glow":
            d.ellipse([cc[0] - cr * 0.3, cc[1] - cr * 0.2, cc[0] + cr * 0.3, cc[1] + cr * 0.3], fill=GOLD)
    elif cave == "sealed":
        rocks(d, cc[0], cc[1] + cr * 0.2, cr * 1.3, seed + 5)
    if trees:
        for i in range(40):
            t = rnd.uniform(0, 1)
            side = rnd.choice([-1, 1])
            if side < 0:
                x = cx + w * lerp(-0.9, -0.35, t); y = base - h * lerp(0.02, 0.62, t) + rnd.uniform(0, 60)
            else:
                x = cx + w * lerp(0.95, 0.3, t); y = base - h * lerp(0.02, 0.36, t) + rnd.uniform(0, 60)
            r = rnd.uniform(14, 26)
            c = rnd.choice([DGREEN, GREEN])
            d.ellipse([x - r, y - r, x + r, y + r], fill=c, outline=mix(c, DARK, 0.4), width=2)
    return cc, cr

def rocks(d, cx, cy, r, seed):
    rnd = random.Random(seed)
    for i in range(16):
        x = cx + rnd.uniform(-1, 1) * r; y = cy - abs(rnd.gauss(0, 0.45)) * r
        boulder(d, x, y, rnd.uniform(0.25, 0.5) * r, rnd)

def boulder(d, x, y, r, rnd, col=None):
    col = col or rnd.choice([ROCK, ROCKD, (132, 120, 96)])
    n = 7
    pts = [(x + math.cos(i / n * 6.28 + rnd.uniform(-.2, .2)) * r * rnd.uniform(.75, 1.1),
            y + math.sin(i / n * 6.28) * r * 0.8 * rnd.uniform(.75, 1.1)) for i in range(n)]
    d.polygon(pts, fill=col, outline=DARK)
    d.line(pts + [pts[0]], fill=DARK, width=3)
    d.line([(x - r * 0.4, y - r * 0.2), (x + r * 0.1, y - r * 0.4)], fill=mix(col, CREAM, 0.4), width=3)

# ---------- figures ----------
def person(d, x, y, s, kind="villager", pose=None, face=1, sit=False, col=None, noface=False):
    """Flat mural figure. y = feet (or seat) line. s = height in px. noface=True: no eyes (sacred figures)."""
    pose = pose or {}
    o = max(2, int(s * 0.012))
    skin = GOLD if kind == "buddha" else SKIN
    if kind in ("monk", "buddha"):
        robe = col or (SAFFRON if kind == "monk" else RED)
        low = robe
    elif kind == "oldwoman":
        robe = col or INDIGO; low = (120, 60, 50)
    elif kind == "modern":
        robe = col or (180, 70, 50); low = (60, 70, 96)
    else:
        robe = col or (150, 90, 60); low = (110, 70, 80)
    hy = y - 0.9 * s if not sit else y - 0.58 * s
    sh = hy + 0.12 * s  # shoulders
    wa = sh + 0.32 * s  # waist
    if kind == "buddha":
        d.ellipse([x - 0.17 * s, hy - 0.17 * s, x + 0.17 * s, hy + 0.17 * s], fill=None, outline=GOLD, width=max(3, int(s * 0.02)))
        d.ellipse([x - 0.15 * s, hy - 0.15 * s, x + 0.15 * s, hy + 0.15 * s], outline=mix(GOLD, CREAM, .5), width=2)
    # lower body
    if sit:
        d.ellipse([x - 0.3 * s, wa - 0.06 * s, x + 0.3 * s, y + 0.02 * s], fill=low, outline=DARK, width=o)
    else:
        st = pose.get("stride", 0.0)
        d.polygon([(x - 0.12 * s, wa), (x + 0.12 * s, wa), (x + (0.13 + st) * s, y - 0.04 * s), (x - (0.13 + st) * s, y - 0.04 * s)],
                  fill=low, outline=DARK)
        d.line([(x - 0.12 * s, wa), (x - (0.13 + st) * s, y - 0.04 * s)], fill=DARK, width=o)
        d.line([(x + 0.12 * s, wa), (x + (0.13 + st) * s, y - 0.04 * s)], fill=DARK, width=o)
        if kind == "oldwoman":
            for k in range(3):
                yy = lerp(wa, y, 0.3 + k * 0.22)
                d.line([(x - 0.13 * s, yy), (x + 0.13 * s, yy)], fill=GOLD, width=max(2, o))
        for fx in (-1, 1):
            fxx = x + fx * (0.08 + st * 0.8) * s
            fa, fb = sorted([fxx - 0.04 * s * face, fxx + 0.06 * s * face]); d.ellipse([fa, y - 0.05 * s, fb, y], fill=skin, outline=DARK, width=max(1, o - 1))
    # arms (behind torso for far arm)
    def arm(key, default):
        hx, hy2 = pose.get(key, default)
        ax, ay = x + hx * s, sh + hy2 * s
        sx = x + (0.1 if hx > 0 else -0.1) * s
        mx, my = (sx + ax) / 2, (sh + ay) / 2 + 0.05 * s
        aw = max(4, int(s * 0.055))
        sleeve = skin if kind in ("monk", "buddha", "villager") else robe
        d.line([(sx, sh + 0.02 * s), (mx, my), (ax, ay)], fill=DARK, width=aw + 2 * o, joint="curve")
        d.line([(sx, sh + 0.02 * s), (mx, my), (ax, ay)], fill=sleeve, width=aw, joint="curve")
        d.ellipse([ax - 0.03 * s, ay - 0.03 * s, ax + 0.03 * s, ay + 0.03 * s], fill=skin, outline=DARK, width=max(1, o - 1))
        return ax, ay
    L = arm("l", (-0.14, 0.28)); R = arm("r", (0.14, 0.28))
    # torso
    tor = [(x - 0.11 * s, sh), (x + 0.11 * s, sh), (x + 0.13 * s, wa), (x - 0.13 * s, wa)]
    tcol = skin if kind == "villager" and not col else robe
    d.polygon(tor, fill=tcol, outline=DARK)
    d.line(tor + [tor[0]], fill=DARK, width=o)
    if kind in ("monk", "buddha"):
        # bare right shoulder + sash
        d.polygon([(x + 0.02 * s, sh), (x + 0.11 * s, sh), (x + 0.12 * s, sh + 0.12 * s)], fill=skin)
        d.line([(x + 0.02 * s, sh), (x + 0.13 * s, wa)], fill=mix(robe, DARK, 0.4), width=max(2, o))
    if kind == "villager" and not col:
        d.polygon([(x - 0.13 * s, wa - 0.05 * s), (x + 0.13 * s, wa - 0.05 * s), (x + 0.13 * s, wa), (x - 0.13 * s, wa)], fill=RED)
    # neck + head
    d.rectangle([x - 0.025 * s, hy + 0.05 * s, x + 0.025 * s, sh + 0.01 * s], fill=skin)
    r = 0.075 * s
    d.ellipse([x - r, hy - r, x + r, hy + r * 1.05], fill=skin, outline=DARK, width=o)
    if kind == "buddha":
        d.ellipse([x - r * 0.95, hy - r * 1.05, x + r * 0.95, hy - r * 0.1], fill=(40, 40, 60))
        d.polygon([(x - r * 0.3, hy - r * 0.9), (x + r * 0.3, hy - r * 0.9), (x, hy - r * 1.7)], fill=GOLD, outline=DARK)
    elif kind == "monk":
        d.arc([x - r, hy - r, x + r, hy + r], 200, 340, fill=mix(SKIN, DARK, 0.25), width=max(2, o))
    elif kind == "oldwoman":
        d.chord([x - r * 1.02, hy - r * 1.05, x + r * 1.02, hy + r * 0.4], 180, 360, fill=(210, 210, 200), outline=DARK)
        d.ellipse([x - r * 1.5 * face - r * 0.4, hy - r * 0.9, x - r * 1.5 * face + r * 0.4, hy - r * 0.1], fill=(210, 210, 200), outline=DARK)
    elif kind == "modern":
        d.chord([x - r * 1.05, hy - r * 1.1, x + r * 1.05, hy + r * 0.3], 160, 380, fill=(40, 30, 24))
    else:
        d.chord([x - r * 1.02, hy - r * 1.08, x + r * 1.02, hy + r * 0.2], 180, 360, fill=(40, 30, 24))
        d.ellipse([x - r * 0.35, hy - r * 1.55, x + r * 0.35, hy - r * 0.85], fill=(40, 30, 24))
    if noface: return L, R
    # eye + brow (profile-ish)
    ex = x + face * r * 0.35
    d.line([(ex - r * 0.25, hy - r * 0.05), (ex + r * 0.25, hy - r * 0.1)], fill=DARK, width=max(2, o))
    d.line([(ex - r * 0.3, hy - r * 0.35), (ex + r * 0.3, hy - r * 0.4)], fill=DARK, width=max(1, o - 1))
    return L, R

def bowl(d, x, y, r, col=CREAM):
    d.chord([x - r, y - r * 0.9, x + r, y + r * 0.9], 0, 180, fill=col, outline=DARK, width=max(2, int(r * 0.08)))
    d.ellipse([x - r, y - r * 0.22, x + r, y + r * 0.22], fill=mix(col, BROWN, 0.25), outline=DARK, width=max(2, int(r * 0.06)))
    d.arc([x - r * 0.85, y - r * 0.2, x + r * 0.85, y + r * 0.62], 20, 160, fill=INDIGO, width=max(2, int(r * 0.1)))
    d.rectangle([x - r * 0.35, y + r * 0.85, x + r * 0.35, y + r * 1.0], fill=col, outline=DARK)

def chedi(d, x, y, s, col=GOLD):
    d.rectangle([x - 0.5 * s, y - 0.18 * s, x + 0.5 * s, y], fill=WHITE, outline=DARK, width=3)
    d.rectangle([x - 0.38 * s, y - 0.32 * s, x + 0.38 * s, y - 0.18 * s], fill=WHITE, outline=DARK, width=3)
    d.chord([x - 0.32 * s, y - 0.75 * s, x + 0.32 * s, y - 0.1 * s], 180, 360, fill=col, outline=DARK, width=3)
    d.polygon([(x - 0.12 * s, y - 0.52 * s), (x + 0.12 * s, y - 0.52 * s), (x, y - 1.3 * s)], fill=col, outline=DARK)
    for k in range(5):
        yy = lerp(y - 0.6 * s, y - 1.1 * s, k / 5)
        ww = lerp(0.12, 0.03, k / 5) * s
        d.line([(x - ww, yy), (x + ww, yy)], fill=DARK, width=2)

def flame(d, x, y, s):
    d.polygon([(x - 0.5 * s, y), (x - 0.3 * s, y - 0.9 * s), (x - 0.05 * s, y - 0.5 * s), (x + 0.1 * s, y - 1.3 * s),
               (x + 0.3 * s, y - 0.6 * s), (x + 0.45 * s, y - 0.9 * s), (x + 0.5 * s, y)], fill=(222, 120, 40), outline=DARK)
    d.polygon([(x - 0.25 * s, y), (x - 0.05 * s, y - 0.6 * s), (x + 0.12 * s, y - 0.75 * s), (x + 0.25 * s, y)], fill=(244, 200, 90))

def glow(img, x, y, r, col=(255, 200, 110), a=170):
    lay = Image.new("RGBA", img.size, col + (0,))
    d = ImageDraw.Draw(lay)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))
    lay = lay.filter(ImageFilter.GaussianBlur(r * 0.45))
    img.paste(lay, (0, 0), lay)

def darken(img, a, col=(20, 16, 30)):
    lay = Image.new("RGB", img.size, col)
    return Image.blend(img, lay, a)

def fields(d, y0, y1, seed):
    rnd = random.Random(seed)
    y = y0
    while y < y1:
        h = rnd.uniform(40, 90) * (0.5 + (y - y0) / (y1 - y0))
        x = -50
        while x < SW + 50:
            w = rnd.uniform(160, 340)
            c = rnd.choice([LGREEN, (176, 168, 104), (160, 150, 92), SAND])
            d.polygon([(x, y), (x + w, y + rnd.uniform(-8, 8)), (x + w, y + h), (x, y + h)], fill=c, outline=mix(c, DARK, 0.35))
            x += w
        y += h

def river(d, y0, y1, seed, col=(132, 156, 160)):
    rnd = random.Random(seed)
    pts_l, pts_r = [], []
    for i in range(30):
        t = i / 29; y = lerp(y0, y1, t)
        x = SW * 0.5 + math.sin(t * 7 + seed) * SW * 0.25
        w = lerp(10, 90, t)
        pts_l.append((x - w, y)); pts_r.append((x + w, y))
    d.polygon(pts_l + pts_r[::-1], fill=col, outline=mix(col, DARK, 0.3))
    d.line(pts_l, fill=mix(col, DARK, 0.3), width=3); d.line(pts_r, fill=mix(col, DARK, 0.3), width=3)

def village_house(d, x, y, s):
    d.rectangle([x - 0.5 * s, y - 0.35 * s, x + 0.5 * s, y - 0.1 * s], fill=BROWN, outline=DARK, width=2)
    for k in (-0.4, 0, 0.4):
        d.line([(x + k * s, y - 0.1 * s), (x + k * s, y)], fill=DARK, width=3)
    d.polygon([(x - 0.7 * s, y - 0.35 * s), (x + 0.7 * s, y - 0.35 * s), (x + 0.35 * s, y - 0.8 * s), (x - 0.35 * s, y - 0.8 * s)],
              fill=(150, 104, 64), outline=DARK)
    d.line([(x - 0.35 * s, y - 0.8 * s), (x - 0.45 * s, y - 0.95 * s)], fill=DARK, width=3)
    d.line([(x + 0.35 * s, y - 0.8 * s), (x + 0.45 * s, y - 0.95 * s)], fill=DARK, width=3)

# ---------- finishing ----------
_tex = None
def texture():
    global _tex
    if _tex is None:
        rng = np.random.default_rng(7)
        big = Image.fromarray((rng.random((SH // 8, SW // 8)) * 255).astype(np.uint8)).resize((SW, SH), Image.BICUBIC)
        big = np.asarray(big.filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
        fine = rng.normal(0, 1, (SH, SW)).astype(np.float32)
        t = 0.9 + 0.13 * big + 0.03 * fine
        # cracks / plaster spots
        spots = np.zeros((SH, SW), np.float32)
        sp = Image.new("L", (SW, SH), 0); sd = ImageDraw.Draw(sp)
        r = random.Random(4)
        for _ in range(260):
            x, y = r.uniform(0, SW), r.uniform(0, SH); rr = r.uniform(2, 9)
            sd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=r.randint(40, 110))
        for _ in range(30):
            x, y = r.uniform(0, SW), r.uniform(0, SH)
            pts = [(x, y)]
            for k in range(8):
                x += r.uniform(-30, 30); y += r.uniform(5, 40); pts.append((x, y))
            sd.line(pts, fill=60, width=1)
        spots = np.asarray(sp.filter(ImageFilter.GaussianBlur(1)), np.float32) / 255
        t = t * (1 - 0.25 * spots)
        _tex = t[..., None]
    return _tex

def finish(img):
    img = img.filter(ImageFilter.SMOOTH)
    a = np.asarray(img, np.float32)
    # warm, slightly faded mural grade
    a = a * 0.86 + np.array([212, 188, 140]) * 0.14
    a = a * texture()
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
