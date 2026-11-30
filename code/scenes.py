import math, random
from PIL import Image, ImageDraw
from art import *

def base_landscape(seed=1, sky=(SKY, SAND), hz=900, dusk=False):
    img = new(*sky)
    d = ImageDraw.Draw(img)
    clouds(d, 250, seed, 4)
    ridge(d, hz - 120, 260, seed + 1, mix(INDIGO, SKY, 0.45))
    ridge(d, hz, 220, seed + 2, mix(GREEN, SKY, 0.4), trees=(mix(GREEN, SKY, 0.2), 4, 10))
    mist(img, hz - 40, 140)
    return img, d

# ---------------- scenes ----------------
def s_villager_dusk():
    img, d = base_landscape(11, sky=((210, 140, 80), (222, 186, 120)))
    d.ellipse([880, 420, 1040, 580], fill=(236, 180, 90), outline=DARK, width=3)
    hooked_peak(d, 520, 1500, 1050, cave="open")
    mist(img, 1350, 200)
    d = ImageDraw.Draw(img)
    ridge(d, 1650, 120, 5, GREEN, trees=(DGREEN, 3, 22))
    d.polygon([(560, 1560), (700, 1560), (900, SH), (300, SH)], fill=SAND, outline=DARK)
    forest(d, 1700, 2250, 10, 4, 1.4)
    L, R = person(d, 640, 1960, 600, "villager", pose={"r": (0.22, 0.12), "l": (0.1, 0.16), "stride": 0.06}, face=1)
    bowl(d, R[0] + 10, R[1] - 25, 45)
    return finish(img)

def s_cave_face(sealed=False, storm=False):
    img = new((70, 76, 96), (140, 128, 104)) if storm else new(SKY, SAND)
    d = ImageDraw.Draw(img)
    if not storm:
        clouds(d, 200, 21, 3)
    # big rock face filling the frame with a cave mouth
    d.polygon([(-50, 500), (300, 380), (700, 420), (1100, 330), (SW + 50, 420), (SW + 50, SH), (-50, SH)], fill=ROCK, outline=DARK)
    rnd = random.Random(2)
    for i in range(40):
        x, y = rnd.uniform(0, SW), rnd.uniform(500, 2200)
        d.arc([x - 120, y - 25, x + 120, y + 25], 190, 340, fill=ROCKD, width=4)
    cx, cy, r = 648, 1250, 330
    if sealed:
        d.chord([cx - r, cy - r * 1.2, cx + r, cy + r * 1.2], 180, 360, fill=(36, 26, 20), outline=DARK, width=6)
        d.rectangle([cx - r, cy, cx + r, cy + 260], fill=(36, 26, 20))
        rnd = random.Random(9)
        for i in range(34):
            x = cx + rnd.uniform(-1.1, 1.1) * r; y = cy + 260 - abs(rnd.gauss(0, 0.55)) * r * 1.4
            boulder(d, x, y, rnd.uniform(60, 120), rnd)
    else:
        d.chord([cx - r, cy - r * 1.2, cx + r, cy + r * 1.2], 180, 360, fill=(36, 26, 20), outline=DARK, width=6)
        d.rectangle([cx - r, cy, cx + r, cy + 260], fill=(36, 26, 20))
    for x in (120, 1150):
        tree(d, x, 1700, 2.0, random.Random(x))
    forest(d, 1800, 2280, 10, 33, 1.5)
    return finish(img), (cx, cy, r)

def rockfall_anim(cave, seed=5):
    cx, cy, r = cave
    rnd = random.Random(seed)
    rocks_ = []
    for i in range(30):
        tx = cx + rnd.uniform(-1.05, 1.05) * r
        ty = cy + 260 - abs(rnd.gauss(0, 0.55)) * r * 1.4
        rocks_.append((tx, ty, rnd.uniform(60, 120), rnd.uniform(0.0, 0.5), random.Random(i)))
    rocks_.sort(key=lambda k: -k[1])
    def anim(img, t, dur):
        d = ImageDraw.Draw(img)
        for tx, ty, rr, t0, rr_rnd in rocks_:
            u = (t - t0) / 0.35
            if u <= 0: continue
            u = min(1, u)
            y = lerp(-200, ty, u * u)
            boulder(d, tx, y, rr, random.Random(int(tx)))
            if u < 1:
                d.line([(tx, y - rr - 20), (tx, y - rr - 160)], fill=CREAM, width=4)
        if t > 0.25:
            a = max(0, 1 - (t - 0.25) / 0.6)
            if a > 0:
                mist(img, cy + 200, 400, int(170 * a), (196, 180, 150))
    return anim

def s_peak(label_side=False, seed=31, mood="day"):
    if mood == "sunrise":
        img = new((214, 128, 70), (232, 196, 130)); d = ImageDraw.Draw(img)
        d.ellipse([170, 640, 390, 860], fill=(240, 186, 90), outline=DARK, width=3)
    else:
        img = new(SKY, SAND); d = ImageDraw.Draw(img)
    clouds(d, 260, seed, 4)
    ridge(d, 1250, 300, seed + 1, mix(INDIGO, SKY, 0.5))
    mist(img, 1200, 200)
    d = ImageDraw.Draw(img)
    cc = hooked_peak(d, 700, 1750, 1150, cave="open")
    mist(img, 1650, 240)
    d = ImageDraw.Draw(img)
    ridge(d, 1900, 160, seed + 3, GREEN, trees=(DGREEN, 3, 24))
    fields(d, 1950, SH, seed)
    for x in (180, 1100):
        village_house(d, x, 2150, 160)
    forest(d, 2000, 2300, 6, seed, 1.2)
    return finish(img), cc

def s_cliff_close():
    img = new(SKY, SAND); d = ImageDraw.Draw(img)
    clouds(d, 300, 41, 3)
    hooked_peak(d, 400, 2900, 2700, cave="open", w=1900)
    mist(img, 1900, 320)
    return finish(img)

def s_grandma():
    img = new((60, 50, 56), (110, 80, 56)); d = ImageDraw.Draw(img)
    # hut interior: bamboo wall, open window to night peak
    for x in range(0, SW, 36):
        d.rectangle([x, 0, x + 34, SH], fill=mix((150, 112, 66), DARK, 0.15 * (x // 36 % 2)), outline=DARK)
    d.rectangle([700, 260, 1240, 900], fill=(48, 58, 88), outline=DARK, width=8)
    for k in range(25):
        rr = random.Random(k); x, y = rr.uniform(710, 1230), rr.uniform(270, 600)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=CREAM)
    d2 = ImageDraw.Draw(img)
    pts = peak_pts(980, 900, 450)
    d2.polygon(pts, fill=(70, 74, 86), outline=DARK)
    d.rectangle([0, 1500, SW, SH], fill=(118, 84, 54), outline=DARK)
    for y in range(1520, SH, 60):
        d.line([(0, y), (SW, y)], fill=mix((118, 84, 54), DARK, 0.4), width=3)
    glow(img, 640, 1620, 520, (255, 170, 80), 150)
    d = ImageDraw.Draw(img)
    # fire with tripod pot
    for a, b in [((560, 1700), (720, 1700)), ((580, 1720), (700, 1690))]:
        d.line([a, b], fill=BROWN, width=18)
    flame(d, 640, 1700, 150)
    L, R = person(d, 330, 1780, 860, "oldwoman", pose={"r": (0.45, -0.38), "l": (0.1, 0.3)}, face=1, sit=True)
    person(d, 980, 1840, 560, "villager", pose={"r": (-0.1, 0.3), "l": (-0.18, 0.28)}, face=-1, sit=True)
    person(d, 1150, 1900, 470, "villager", pose={"r": (-0.12, 0.3), "l": (-0.18, 0.3)}, face=-1, sit=True, col=(170, 120, 60))
    return finish(img)

def s_buddha_walk():
    img, d = base_landscape(51)
    d = ImageDraw.Draw(img)
    hooked_peak(d, 950, 1350, 650, cave="open")
    mist(img, 1300, 200)
    d = ImageDraw.Draw(img)
    ridge(d, 1500, 120, 52, GREEN, trees=(DGREEN, 3, 20))
    d.rectangle([0, 1500, SW, SH], fill=LGREEN)
    d.polygon([(-50, 2000), (SW + 50, 1700), (SW + 50, 1820), (-50, 2150)], fill=SAND, outline=DARK)
    forest(d, 1550, 1700, 8, 53, 1.0)
    person(d, 300, 2060, 640, "monk", pose={"stride": 0.05, "r": (0.16, 0.25)}, col=(170, 100, 50))
    person(d, 520, 2010, 680, "monk", pose={"stride": 0.05}, col=(180, 108, 46))
    person(d, 860, 1940, 820, "buddha", pose={"stride": 0.06, "r": (0.2, 0.05)})
    forest(d, 2150, 2320, 6, 54, 1.6)
    return finish(img)

def s_cave_glow(treasure=False, bowls=False):
    img = new((34, 26, 22), (64, 46, 32)); d = ImageDraw.Draw(img)
    rnd = random.Random(61)
    # cave walls (arch frame)
    d.polygon([(0, 0), (SW, 0), (SW, SH), (1180, SH), (1220, 1200), (1100, 600), (800, 380), (480, 380), (180, 640), (80, 1300), (120, SH), (0, SH)],
              fill=(92, 78, 60), outline=DARK)
    for i in range(30):
        x, y = rnd.choice([rnd.uniform(0, 200), rnd.uniform(1100, SW)]), rnd.uniform(0, SH)
        d.arc([x - 80, y - 20, x + 80, y + 20], 190, 340, fill=(60, 50, 40), width=4)
    d.rectangle([0, 1900, SW, SH], fill=(80, 64, 48))
    glow(img, 648, 1350, 560, (255, 196, 100), 190)
    d = ImageDraw.Draw(img)
    if not treasure and not bowls:
        # relic casket on a stone ledge with rays
        for a in range(0, 360, 15):
            ex = 648 + math.cos(math.radians(a)) * 520; ey = 1250 + math.sin(math.radians(a)) * 520
            d.line([(648, 1250), (ex, ey)], fill=(232, 190, 110), width=3)
        d.rectangle([420, 1500, 880, 1600], fill=ROCK, outline=DARK, width=4)
        chedi(d, 650, 1500, 300)
        glow(img, 650, 1270, 120, (255, 240, 180), 220)
    else:
        d.rectangle([140, 1650, 1160, 1720], fill=ROCK, outline=DARK, width=4)
        d.rectangle([140, 1200, 1160, 1260], fill=ROCK, outline=DARK, width=4)
        if treasure:
            for i in range(26):
                x = rnd.uniform(200, 1100); y = rnd.choice([1650, 1200]) - rnd.uniform(10, 30)
                rr = rnd.uniform(18, 34)
                if rnd.random() < 0.6:
                    d.ellipse([x - rr, y - rr * 0.5, x + rr, y + rr * 0.5], fill=GOLD, outline=DARK, width=3)
                else:
                    c = rnd.choice([(150, 40, 50), (50, 110, 120), (200, 200, 220)])
                    d.polygon([(x, y - rr), (x + rr * 0.7, y), (x, y + rr * 0.6), (x - rr * 0.7, y)], fill=c, outline=DARK)
            for x in (300, 980):
                d.ellipse([x - 40, 1100, x + 40, 1180], outline=GOLD, width=10)
            d.rectangle([520, 1520, 780, 1650], fill=BROWN, outline=DARK, width=4)
            d.rectangle([520, 1500, 780, 1540], fill=GOLD, outline=DARK, width=3)
        if bowls:
            for row, y in ((0, 1640), (1, 1190)):
                for i in range(5):
                    bowl(d, 250 + i * 200 + row * 40, y - 50, 70, mix(CREAM, (180, 200, 190), (i % 2) * 0.4))
    return finish(img)

def s_carry_bowls():
    img, d = base_landscape(71, sky=((206, 160, 110), SAND))
    d = ImageDraw.Draw(img)
    cc, cr = hooked_peak(d, 820, 1700, 1150, cave="open")
    mist(img, 1500, 200)
    d = ImageDraw.Draw(img)
    d.polygon([(cc[0] - 40, cc[1] + 70), (cc[0] + 40, cc[1] + 70), (400, SH), (-100, SH)], fill=SAND, outline=DARK)
    forest(d, 1800, 2250, 8, 72, 1.4)
    L, R = person(d, 360, 2050, 640, "villager", pose={"l": (-0.2, 0.05), "r": (0.2, 0.05), "stride": 0.07}, face=-1)
    # carrying pole with two baskets of bowls
    d.line([(60, 1505), (660, 1505)], fill=BROWN, width=14)
    for bx in (110, 610):
        d.line([(bx, 1505), (bx - 50, 1650)], fill=DARK, width=3); d.line([(bx, 1505), (bx + 50, 1650)], fill=DARK, width=3)
        d.chord([bx - 75, 1600, bx + 75, 1720], 0, 180, fill=(170, 130, 70), outline=DARK, width=3)
        for k in range(3):
            bowl(d, bx - 40 + k * 40, 1640 - k * 8, 30)
    return finish(img)

def s_shelf():
    img = new((150, 112, 66), (120, 86, 50)); d = ImageDraw.Draw(img)
    for x in range(0, SW, 140):
        d.rectangle([x, 0, x + 138, SH], fill=mix((156, 116, 70), DARK, 0.1 * (x // 140 % 2)), outline=DARK, width=3)
    d.rectangle([150, 1250, 1150, 1300], fill=BROWN, outline=DARK, width=4)
    for x in (200, 1100):
        d.polygon([(x, 1300), (x + 30, 1300), (x + 15, 1420)], fill=BROWN, outline=DARK)
    bowl(d, 648, 1180, 140)
    glow(img, 648, 1150, 360, (255, 220, 160), 80)
    d = ImageDraw.Draw(img)
    # window with dusty light
    d.rectangle([780, 380, 1150, 860], fill=(196, 196, 170), outline=DARK, width=8)
    d.line([(965, 380), (965, 860)], fill=DARK, width=6)
    # cobweb
    for k in range(5):
        d.arc([60 - k * 40, 60 - k * 40, 260 + k * 40, 260 + k * 40], 0, 90, fill=(210, 200, 180), width=2)
    return finish(img)

def s_modern():
    img = new(SKY, SAND); d = ImageDraw.Draw(img)
    clouds(d, 250, 81, 3)
    # town row houses + power lines
    for i, x in enumerate(range(-40, SW, 280)):
        h = 520 + (i % 3) * 90
        d.rectangle([x, 1500 - h, x + 270, 1500], fill=mix(CREAM, OCHRE, (i % 2) * 0.4), outline=DARK, width=4)
        d.rectangle([x + 40, 1500 - h + 80, x + 230, 1500 - h + 220], fill=(110, 130, 130), outline=DARK, width=3)
        d.rectangle([x + 60, 1240, x + 210, 1500], fill=(90, 80, 70), outline=DARK, width=3)
        for k in range(8):
            d.line([(x + 60 + k * 19, 1240), (x + 60 + k * 19, 1500)], fill=DARK, width=2)
    d.line([(1000, 1520), (1000, 600)], fill=(110, 110, 110), width=20)
    for k in range(3):
        d.line([(-50, 700 + k * 30), (1000, 650 + k * 30), (SW + 50, 720 + k * 30)], fill=DARK, width=3)
    d.rectangle([0, 1500, SW, SH], fill=(170, 160, 140))
    d.line([(0, 1500), (SW, 1500)], fill=DARK, width=4)
    L, R = person(d, 360, 2080, 760, "modern", pose={"r": (0.42, 0.12)}, face=1, col=(60, 110, 130))
    L2, R2 = person(d, 930, 2080, 740, "modern", pose={"l": (-0.4, 0.14)}, face=-1, col=(180, 70, 50))
    # umbrella being handed over
    ux, uy = (R[0] + L2[0]) / 2, R[1]
    d.line([(ux - 100, uy - 10), (ux + 110, uy + 10)], fill=DARK, width=12)
    d.polygon([(ux - 60, uy - 30), (ux + 90, uy - 6), (ux + 90, uy + 26), (ux - 60, uy + 10)], fill=RED, outline=DARK)
    # speech bubble with question mark-ish swirl
    d.ellipse([60, 820, 430, 1060], fill=CREAM, outline=DARK, width=4)
    d.polygon([(250, 1050), (300, 1050), (330, 1200)], fill=CREAM, outline=DARK)
    bowl(d, 245, 960, 55)
    return finish(img)

def s_storm():
    img = new((40, 44, 66), (96, 92, 96)); d = ImageDraw.Draw(img)
    clouds(d, 300, 91, 5, col=(84, 88, 110))
    clouds(d, 520, 92, 4, col=(70, 74, 96))
    cc = hooked_peak(d, 650, 1850, 1250, cave="open")
    ridge(d, 2000, 140, 93, (60, 72, 56), trees=((44, 56, 44), 3, 24))
    img = darken(img, 0.15)
    return finish(img), cc

def storm_anim():
    pts = [(820, 0), (760, 220), (840, 300), (700, 520), (790, 590), (640, 820), (700, 860), (600, 1030)]
    def anim(img, t, dur):
        flashes = [(0.22, 0.32), (0.4, 0.46)]
        on = any(a <= t <= b for a, b in flashes)
        if on:
            ov = Image.new("RGB", img.size, (230, 230, 250))
            img.paste(Image.blend(img, ov, 0.35))
            d = ImageDraw.Draw(img)
            d.line(pts, fill=(250, 246, 200), width=18, joint="curve")
            d.line(pts, fill=(255, 255, 255), width=7, joint="curve")
    return anim

def s_monk_cave(candle=True, two=False, bow=False):
    img = new((26, 20, 18), (50, 38, 28)); d = ImageDraw.Draw(img)
    d.polygon([(0, 0), (SW, 0), (SW, SH), (1200, SH), (1240, 1100), (1080, 520), (648, 360), (220, 520), (60, 1100), (90, SH), (0, SH)],
              fill=(84, 70, 54), outline=DARK)
    rnd = random.Random(101)
    for i in range(30):
        x, y = rnd.choice([rnd.uniform(0, 180), rnd.uniform(1120, SW)]), rnd.uniform(0, SH)
        d.arc([x - 80, y - 20, x + 80, y + 20], 190, 340, fill=(56, 46, 36), width=4)
    d.rectangle([0, 1950, SW, SH], fill=(74, 60, 46))
    glow(img, 648, 1500, 620, (255, 176, 90), 150)
    d = ImageDraw.Draw(img)
    if not two:
        person(d, 648, 1960, 1050, "monk", pose={"l": (-0.08, 0.36), "r": (0.08, 0.36)}, face=1, sit=True)
        if candle:
            d.rectangle([980, 1840, 1010, 1960], fill=CREAM, outline=DARK, width=3)
            flame(d, 995, 1840, 44)
            glow(img, 995, 1800, 130, (255, 220, 140), 200)
    else:
        person(d, 420, 1960, 980, "monk", pose={"r": (0.3, 0.1), "l": (-0.08, 0.36)}, face=1, sit=True)
        if bow:
            # disciple prostrating
            dx, dy = 960, 1960
            d.ellipse([dx - 200, dy - 170, dx + 170, dy + 10], fill=(176, 104, 48), outline=DARK, width=5)
            d.ellipse([dx - 290, dy - 120, dx - 170, dy], fill=SKIN, outline=DARK, width=5)
            for hx in (-330, -300):
                d.ellipse([dx + hx - 30, dy - 50, dx + hx + 30, dy + 5], fill=SKIN, outline=DARK, width=4)
        else:
            person(d, 950, 1980, 860, "monk", pose={"l": (-0.05, 0.12), "r": (-0.02, 0.14)}, face=-1, sit=True, col=(176, 104, 48))
        d.rectangle([660, 1860, 690, 1960], fill=CREAM, outline=DARK, width=3)
        flame(d, 675, 1860, 40)
        glow(img, 675, 1820, 120, (255, 220, 140), 200)
    return finish(img)

def procession_path():
    return [(150, 2200), (520, 2060), (300, 1860), (640, 1700), (480, 1530), (760, 1360), (700, 1200), (850, 1060)]

def s_procession():
    img = new(SKY, SAND); d = ImageDraw.Draw(img)
    clouds(d, 260, 111, 4)
    cc = hooked_peak(d, 760, 2100, 1500, cave="none")
    path = procession_path()
    d.line(path, fill=SAND, width=30, joint="curve")
    d.line(path, fill=mix(SAND, DARK, 0.3), width=4, joint="curve")
    rnd = random.Random(5)
    # small pilgrims along the path
    for i in range(len(path) - 1):
        for k in range(2):
            t = (k + 0.5) / 2
            x = lerp(path[i][0], path[i + 1][0], t); y = lerp(path[i][1], path[i + 1][1], t)
            s = lerp(170, 70, (2200 - y) / 1140)
            kind = "monk" if (i + k) % 3 == 0 else "villager"
            col = WHITE if (i + k) % 3 == 1 else None
            person(d, x, y, s, kind, pose={"stride": 0.05}, face=1 if path[i + 1][0] > path[i][0] else -1, col=col)
    mist(img, 900, 260)
    return finish(img)

def s_reliquary():
    img = new((200, 196, 176), SAND); d = ImageDraw.Draw(img)
    clouds(d, 240, 121, 4)
    ridge(d, 1400, 260, 122, mix(INDIGO, SKY, 0.5))
    mist(img, 1350, 260)
    d = ImageDraw.Draw(img)
    # summit rock platform
    d.polygon([(100, 1750), (400, 1560), (900, 1540), (1200, 1720), (SW + 50, SH), (-50, SH)], fill=ROCK, outline=DARK)
    for k in range(14):
        rr = random.Random(k); x, y = rr.uniform(150, 1150), rr.uniform(1700, 2250)
        d.arc([x - 90, y - 20, x + 90, y + 20], 190, 340, fill=ROCKD, width=3)
    chedi(d, 648, 1640, 520)
    for x in (360, 940):
        d.ellipse([x - 26, 1580, x + 26, 1640], fill=(232, 220, 190), outline=DARK, width=3)  # flower offerings
        for a in range(0, 360, 60):
            d.ellipse([x + math.cos(math.radians(a)) * 30 - 14, 1590 + math.sin(math.radians(a)) * 20 - 14,
                       x + math.cos(math.radians(a)) * 30 + 14, 1590 + math.sin(math.radians(a)) * 20 + 14], fill=(236, 200, 90), outline=DARK)
    glow(img, 648, 1200, 360, (255, 236, 170), 110)
    mist(img, 1950, 300, 170)
    return finish(img)

def s_jeep():
    img = new(SKY, SAND); d = ImageDraw.Draw(img)
    clouds(d, 260, 131, 4)
    ridge(d, 1000, 300, 132, mix(INDIGO, SKY, 0.5))
    # steep slope diagonal
    d.polygon([(-50, 2300), (-50, 1500), (SW + 50, 700), (SW + 50, 2300)], fill=(150, 130, 92), outline=DARK)
    d.polygon([(-50, 1700), (SW + 50, 900), (SW + 50, 1080), (-50, 1900)], fill=SAND, outline=DARK)
    rnd = random.Random(7)
    for i in range(40):
        t = rnd.uniform(0, 1); x = lerp(-50, SW + 50, t); y = lerp(1800, 990, t) + rnd.uniform(-60, 60)
        boulder(d, x, y, rnd.uniform(10, 22), rnd)
    forest(d, 1900, 2300, 10, 133, 1.3)
    # jeep tilted on slope
    jeep = Image.new("RGBA", (620, 420), (0, 0, 0, 0)); jd = ImageDraw.Draw(jeep)
    jd.rectangle([40, 150, 580, 300], fill=(110, 120, 80), outline=DARK, width=6)
    jd.polygon([(120, 150), (180, 40), (420, 40), (470, 150)], fill=(110, 120, 80), outline=DARK)
    jd.line([(120, 150), (180, 40), (420, 40), (470, 150)], fill=DARK, width=6)
    jd.polygon([(200, 140), (230, 70), (300, 70), (300, 140)], fill=(150, 170, 170), outline=DARK)
    jd.polygon([(330, 140), (330, 70), (400, 70), (440, 140)], fill=(150, 170, 170), outline=DARK)
    for wx in (150, 470):
        jd.ellipse([wx - 85, 230, wx + 85, 400], fill=(40, 36, 32), outline=DARK, width=5)
        jd.ellipse([wx - 35, 280, wx + 35, 350], fill=ROCK, outline=DARK, width=4)
    jeep = jeep.rotate(30, expand=True, resample=Image.BICUBIC)
    img.paste(jeep, (360, 880), jeep)
    return finish(img)

def s_redline_peak():
    img = new(SKY, SAND); d = ImageDraw.Draw(img)
    clouds(d, 260, 141, 4)
    cc = hooked_peak(d, 760, 2100, 1500, cave="none")
    path = procession_path()
    d.line(path, fill=SAND, width=30, joint="curve")
    mist(img, 900, 260)
    d = ImageDraw.Draw(img)
    chedi(d, 820, 1000, 120)
    return finish(img)

def redline_anim():
    path = procession_path()
    segs = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]
    total = sum(segs)
    def anim(img, t, dur):
        u = min(1, max(0, (t - 0.1) / 0.6)); want = u * total
        pts = [path[0]]; acc = 0
        for i, sl in enumerate(segs):
            if acc + sl <= want:
                pts.append(path[i + 1]); acc += sl
            else:
                f = (want - acc) / sl
                pts.append((lerp(path[i][0], path[i + 1][0], f), lerp(path[i][1], path[i + 1][1], f))); break
        d = ImageDraw.Draw(img)
        if len(pts) > 1:
            d.line(pts, fill=(120, 30, 24), width=16, joint="curve")
            d.line(pts, fill=(196, 50, 40), width=10, joint="curve")
        x, y = pts[-1]
        d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=(196, 50, 40), outline=(120, 30, 24), width=5)
        d.ellipse([path[0][0] - 16, path[0][1] - 16, path[0][0] + 16, path[0][1] + 16], fill=(196, 50, 40))
    return anim
