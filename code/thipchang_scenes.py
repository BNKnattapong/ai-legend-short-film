"""ฉากจริง — หนานทิพย์ช้าง · สไตล์ B จิตรกรรมล้านนา (ink.py + พาเลตสีดิน + ผิวปูน)
ทุกฉากออกแบบบนพิกัด 360x640 แล้ว render ที่ 1296x2304 (เผื่อ Ken Burns ให้ render.py)
รัน: python3 code/thipchang_scenes.py <outdir> [n ...]   → <outdir>/sNN.png + sheet.jpg
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ink
from ink import Scene, ellipse, PAL
from ink_character import general
from thipchang_styles import STYLES, post, chedi, tree, roof, box, full

PAL.update({"grey": "#CFC6B2", "grey_d": "#9C937F", "red": "#C8372D", "sky": "#2B3F6E"})
PAL.update(STYLES["B"]["pal"])
PAL.update({"night": "#46525E", "dusk": "#B98A62", "fire": "#D98A3A", "white": "#F4EBD4"})
FONTB = "/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
PW, PH = 360, 640
CW, CH = 1296, 2304
K = CW / PW

# ---------------- องค์ประกอบ ----------------
def cloud(s, x, y, r, col="cream"):
    """เมฆม้วนแบบจิตรกรรมล้านนา"""
    s.shape([(x - r*1.6, y), (x - r*1.2, y - r*0.8), (x - r*0.3, y - r*1.0), (x + r*0.3, y - r*1.4),
             (x + r*1.2, y - r*0.9), (x + r*1.7, y), (x + r*0.4, y + r*0.25), (x - r*0.6, y + r*0.2)], col, 3)
    s.line([(x - r*0.5, y - r*0.2), (x - r*0.2, y - r*0.6), (x + r*0.2, y - r*0.4), (x, y - r*0.15)], 2.5, taper=0.4)
    s.line([(x + r*0.6, y - r*0.4), (x + r*0.9, y - r*0.7), (x + r*1.1, y - r*0.4)], 2.5, taper=0.4)

def hills(s, y, col="jade_d", amp=60, seed=1):
    rng = np.random.default_rng(seed)
    pts = [(-20, PH)] + [(x, y - amp * (0.4 + 0.6 * rng.random())) for x in range(-20, PW + 60, 70)] + [(PW + 20, PH)]
    s.shape(pts, col, 4)

def ground(s, y, col="grey"):
    s.fill([(0, y), (PW, y), (PW, PH), (0, PH)], col, smooth=False)
    s.line([(-5, y), (PW/2, y + 3), (PW + 5, y)], 4, taper=0.02)

def wall(s, y0, y1, col="salmon_d", cren=True):
    box(s, -10, y0, PW + 10, y1, col, 4)
    for r in range(1, int((y1 - y0) / 26)):
        s.line([(-5, y0 + r*26), (PW + 5, y0 + r*26 + 2)], 2, color="ochre_d", taper=0.05)
    if cren:
        for x in range(-10, PW + 10, 44):
            box(s, x, y0 - 18, x + 26, y0, col, 3)

def person(s, x, y, h=160, kind="villager", arms="down", face=1, back=False, sit=False):
    """คนเต็มตัวแบบจิตรกรรม: เสื้อ ผ้านุ่ง หมวก/ผม ตามบทบาท"""
    robe = {"villager": "cream_d", "hunter": "jade", "mahayot": "cobalt", "soldier": "cobalt_d", "monk": "ochre",
            "official": "cream", "modern": "jade", "elder": "grey"}[kind]
    r = h * 0.1
    hy = y - h + r
    ny = y - h + 2*r
    hip = y - h*(0.25 if sit else 0.45)
    # ขา / ผ้านุ่ง
    if sit:
        s.shape([(x - h*0.22, hip - 4), (x + h*0.28, hip - 4), (x + h*0.3, y), (x - h*0.25, y)], robe + "_d", 3, smooth=False)
    else:
        s.shape([(x - h*0.14, hip), (x + h*0.14, hip), (x + h*0.12, y - h*0.12), (x - h*0.12, y - h*0.12)], "grey_d" if kind != "monk" else "ochre", 3, smooth=False)
        s.line([(x - h*0.07, y - h*0.12), (x - h*0.08, y)], 3.5, taper=0.1)
        s.line([(x + h*0.07, y - h*0.12), (x + h*0.08, y)], 3.5, taper=0.1)
    # ลำตัว
    s.shape([(x - h*0.12, ny + 3), (x + h*0.12, ny + 3), (x + h*0.16, hip + 2), (x - h*0.16, hip + 2)], robe, 3, smooth=False)
    if kind == "monk":
        s.line([(x - h*0.12, ny + 5), (x + h*0.15, hip)], 3, color="ochre_d", taper=0.1)
    if kind == "mahayot":
        s.shape([(x - h*0.09, ny + 12), (x + h*0.09, ny + 12), (x + h*0.1, hip - 6), (x - h*0.1, hip - 6)], "ochre", 2, smooth=False)
    # แขน
    sh, shl = (x + h*0.11, ny + 10), (x - h*0.11, ny + 10)
    A = {"down": [[shl, (x - h*0.19, hip)], [sh, (x + h*0.19, hip)]],
         "up": [[shl, (x - h*0.28, ny - h*0.18)], [sh, (x + h*0.28, ny - h*0.18)]],
         "point": [[shl, (x - h*0.19, hip)], [sh, (x + face*h*0.42, ny + 4)]],
         "aim": [[shl, (x + face*h*0.3, ny + 18)], [sh, (x + face*h*0.4, ny + 12)]],
         "give": [[shl, (x + face*h*0.24, ny + h*0.24)], [sh, (x + face*h*0.3, ny + h*0.2)]],
         "crawl": [[shl, (x - h*0.3, y)], [sh, (x + h*0.3, y)]],
         "sword": [[shl, (x - h*0.19, hip)], [sh, (x + face*h*0.3, ny - h*0.1)]]}[arms]
    for a in A:
        s.line(a, 4, color="salmon_d", taper=0.15)
    if arms == "sword":
        tip = (x + face*h*0.55, ny - h*0.38)
        s.line([(x + face*h*0.3, ny - h*0.1), tip], 3, color="white", taper=0.2)
    # หัว
    s.shape(ellipse(x, hy, r, r * 1.1, 10), "salmon", 3)
    if kind in ("hunter", "villager", "elder", "official"):
        s.shape([(x - r*1.02, hy - r*0.1), (x - r*0.8, hy - r*0.85), (x, hy - r*1.15), (x + r*0.8, hy - r*0.85), (x + r*1.02, hy - r*0.1), (x, hy - r*0.5)], "ink" if kind != "elder" else "cream", 2)
        s.dot(x - face*r*0.2, hy - r*1.25, r*0.42, "ink" if kind != "elder" else "cream")
    if kind == "hunter":
        s.line([(x - r*1.02, hy - r*0.35), (x + r*1.02, hy - r*0.35)], 3.5, color="red", taper=0.05)
    if kind in ("mahayot", "soldier"):
        col = "ochre" if kind == "mahayot" else "grey_d"
        s.shape([(x - r*1.15, hy - r*0.1), (x - r*0.9, hy - r*0.95), (x, hy - r*1.4), (x + r*0.9, hy - r*0.95), (x + r*1.15, hy - r*0.1)], col, 3)
        s.line([(x, hy - r*1.4), (x, hy - r*2.1)], 2.5, taper=0.4)
    if kind == "official":
        s.shape([(x - r*0.9, hy - r*0.7), (x - r*0.6, hy - r*1.6), (x + r*0.6, hy - r*1.6), (x + r*0.9, hy - r*0.7)], "cream", 2, smooth=False)
    if kind == "modern":
        s.shape([(x - r*1.0, hy - r*0.2), (x - r*0.7, hy - r*1.0), (x + r*0.7, hy - r*1.0), (x + r*1.0, hy - r*0.2)], "ink", 2)
    if not back:
        s.dot(x + face*r*0.3, hy, max(1.4, r*0.13), "ink")
        s.dot(x + face*r*0.72, hy, max(1.4, r*0.13), "ink")

def crowd(s, x0, x1, y, h, n, kind="villager", arms="down", face=1, seed=0):
    rng = np.random.default_rng(seed)
    for i in range(n):
        person(s, x0 + (x1 - x0) * (i + 0.5) / n + rng.uniform(-6, 6), y + (i % 2) * 7, h * rng.uniform(0.93, 1.05), kind, arms, face)

def vihara(s, x, y, w, h, body="cobalt"):
    box(s, x - w*0.42, y - h*0.5, x + w*0.42, y, body, 4)
    for i in range(4):
        px = x - w*0.34 + i * w*0.227
        box(s, px - 6, y - h*0.5, px + 6, y, "ochre_d", 2)
    roof(s, x, y - h*0.5, w, h*0.75)

def fence(s, x0, x1, y, h, n=4, holes=None):
    for i in range(n):
        px = x0 + (x1 - x0) * i / max(n - 1, 1)
        box(s, px - 10, y - h, px + 10, y, "ochre_d", 3)
        s.shape(ellipse(px, y - h - 10, 14, 14, 10), "ochre_d", 3)
    s.line([(x0 - 30, y - h*0.85), (x1 + 30, y - h*0.85)], 5, taper=0.02)
    s.line([(x0 - 30, y - h*0.15), (x1 + 30, y - h*0.15)], 4, taper=0.02)
    for hx, hy in holes or []:
        s.shape(ellipse(hx, hy, 7, 6, 8), "ink", 2)

def gun(s, x0, y0, x1, y1):
    s.line([(x0, y0), (x1, y1)], 6, color="ink", taper=0.03, swell=0)
    s.line([(x0, y0), (x0 - 12, y0 + 26)], 10, color="ochre_d", taper=0.1)

def flash(s, x, y, r, col="cream", seed=0):
    pts = []
    for i in range(18):
        a = math.tau * i / 18
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + rr*math.cos(a), y + rr*math.sin(a)))
    s.shape(pts, col, 3, smooth=False)

def paper_label(s, title, sub=None, y=110):
    """ป้ายกระดาษครีมเอียง ขีดแดงด้านล่าง (สไตล์ช่อง)"""
    w = 130 + max(len(title), len(sub or "")) * 4.2
    pts = [(180 - w, y - 34), (180 + w, y - 40), (180 + w + 3, y + (34 if sub else 22)), (180 - w + 2, y + (40 if sub else 28))]
    s.shape(pts, "white", 3, smooth=False)
    s.line([(180 - w + 18, y + (26 if sub else 15)), (180 + w - 18, y + (21 if sub else 10))], 3.5, color="red", taper=0.1)
    s.text((180, y - 12 if sub else y - 6), title, 30, "ink")
    if sub:
        s.text((180, y + 10), sub, 17, "ink")

def phone(s, x, y, w=80, h=150, txt=None):
    box(s, x - w/2, y - h/2, x + w/2, y + h/2, "ink", 3)
    box(s, x - w/2 + 6, y - h/2 + 12, x + w/2 - 6, y + h/2 - 12, "white", 2)
    if txt:
        s.text((x, y - 10), txt, 20, "red")

# ---------------- 32 ฉาก ----------------
def s01(s):  # ECU รูสองรูบนเสารั้ว
    full(s, "ochre_d")
    box(s, 95, -20, 265, 660, "ochre", 4)
    for x in (130, 228):
        s.line([(x, -10), (x + 4, 650)], 3, color="ochre_d", taper=0.02)
    for y in (230, 300):
        s.shape(ellipse(180, y, 20, 17, 12), "ink", 3)
        s.line([(160, y + 18), (200, y + 21)], 2, color="ochre_d")
    for i in range(6):
        s.line([(110, 470 + i*28), (250, 466 + i*28)], 2, color="ochre_d", taper=0.1)

def s02(s):  # กระสุน + แฟลช
    full(s, "night")
    flash(s, 250, 250, 90, "cream")
    s.shape(ellipse(170, 255, 34, 22, 12), "grey_d", 4)
    for i in range(5):
        s.line([(20, 225 + i*14), (130, 245 + i*4)], 2.5, color="red", taper=0.6)

def s03(s):  # WS วัดพระธาตุลำปางหลวง
    full(s, "sky")
    cloud(s, 80, 140, 32); cloud(s, 300, 230, 26)
    hills(s, 400, "jade_d", 50)
    ground(s, 470, "grey")
    vihara(s, 95, 470, 170, 170)
    chedi(s, 255, 470, 300)
    for x in (20, 340):
        tree(s, x, 480, 34, "jade")
    paper_label(s, "วัดพระธาตุลำปางหลวง", "อ.เกาะคา จ.ลำปาง", 560)

def s04(s, label=True):  # แผนที่ล้านนาแตกเป็นเมืองเล็ก
    full(s, "paper")
    s.shape([(80, 150), (200, 115), (290, 175), (305, 320), (265, 490), (190, 560), (110, 520), (70, 350)], "cream", 5)
    hills(s, 640, "jade", 25)
    cities = {"เชียงราย": (230, 175), "เชียงใหม่": (125, 285), "น่าน": (285, 255), "ลำพูน": (150, 355), "ลำปาง": (240, 345), "แพร่": (265, 440)}
    for a, b in (("เชียงใหม่", "ลำพูน"), ("ลำพูน", "ลำปาง"), ("เชียงราย", "เชียงใหม่"), ("ลำปาง", "แพร่")):
        (x0, y0), (x1, y1) = cities[a], cities[b]
        s.line([(x0, y0), ((x0+x1)/2 + 12, (y0+y1)/2 - 10), (x1, y1)], 3.5, color="red", taper=0.1, wobble=0.4)
    for n, (x, y) in cities.items():
        s.shape(ellipse(x, y, 9, 9, 8), "ochre", 2)
        s.text((x, y + 22), n, 16, "ink")
    if label:
        paper_label(s, "พ.ศ. ๒๒๗๕", None, 70)

def s05(s):  # ขุนนางสี่คนแย่งกันคุม
    full(s, "dusk")
    vihara(s, 180, 360, 330, 230, "grey_d")
    ground(s, 470, "grey")
    box(s, 160, 390, 200, 420, "ochre", 3)
    s.line([(180, 390), (180, 372)], 3)
    for x, f, a in ((50, 1, "point"), (120, 1, "give"), (240, -1, "give"), (310, -1, "point")):
        person(s, x, 540, 175, "official", a, f)

def s06(s):  # ทัพลำพูนยกเข้าวัด
    full(s, "sky")
    cloud(s, 90, 120, 28)
    chedi(s, 270, 330, 220)
    wall(s, 330, 470, "salmon_d")
    s.shape([(210, 470), (210, 385), (255, 350), (300, 385), (300, 470)], "ink", 4, smooth=False)
    ground(s, 470, "grey")
    for i in range(3):
        crowd(s, -10 + i*20, 210 + i*10, 520 + i*35, 110 + i*12, 5, "soldier", "down", 1, seed=i)
    person(s, 160, 520, 140, "mahayot", "point", 1)
    s.line([(40, 470), (40, 330)], 3)
    s.fill([(40, 330), (100, 345), (40, 365)], "red", smooth=False)
    paper_label(s, "ท้าวมหายศ", "แม่ทัพจากเมืองลำพูน", 200)

def s07(s):  # เก็บส่วยด้วยดาบ
    full(s, "dusk")
    box(s, 230, 330, 360, 470, "cream_d", 4)
    s.shape([(215, 340), (295, 250), (375, 340)], "ochre_d", 4, smooth=False)
    ground(s, 470, "grey")
    person(s, 100, 560, 230, "soldier", "sword", 1)
    person(s, 250, 560, 170, "villager", "up", -1)
    person(s, 320, 560, 110, "villager", "down", 1, back=True)
    for i in range(3):
        s.shape(ellipse(170 + i*16, 548, 9, 7, 8), "ochre", 2)

def s08(s):  # ปัจจุบัน: บ่นลงโซเชียล
    full(s, "cream")
    box(s, 20, 330, 160, 470, "grey", 4)
    s.text((90, 400), "P", 50, "red")
    phone(s, 230, 280, 150, 270, "แพงไป!")
    s.text((230, 320), "ไลก์ 12", 18, "grey_d")
    person(s, 230, 700, 300, "modern", "give", -1, back=True)

def s09(s):  # ยุคนั้นไม่มีใครกล้าบ่น
    full(s, "night")
    hills(s, 380, "jade_d", 40)
    ground(s, 470, "grey_d")
    crowd(s, 20, 340, 560, 150, 6, "villager", "down", 1, seed=4)
    s.shape(ellipse(290, 110, 30, 30, 10), "cream", 3)

def s10(s):  # เจ้าอาวาสเดินไปบ้านปงยางคก
    full(s, "sky")
    cloud(s, 260, 110, 30)
    hills(s, 400, "jade", 70, seed=3)
    ground(s, 470, "grey")
    box(s, 230, 340, 340, 470, "cream_d", 4)
    s.shape([(210, 350), (285, 270), (360, 350)], "ochre_d", 4, smooth=False)
    for x in (245, 320):
        s.line([(x, 470), (x, 500)], 4)
    tree(s, 30, 480, 40, "jade_d")
    person(s, 120, 560, 200, "monk", "down", 1)
    paper_label(s, "บ้านปงยางคก", "อ.ห้างฉัตร จ.ลำปาง", 590)

def s11(s):  # MCU หนานทิพย์ช้าง
    full(s, "sky")
    cloud(s, 90, 110, 30)
    for x, y, r in ((40, 420, 70), (320, 400, 80), (180, 360, 55)):
        tree(s, x, y, r, "jade_d")
    s.fill([(0, 430), (PW, 410), (PW, PH), (0, PH)], "jade", smooth=False)
    s.line([(300, 640), (322, 170)], 9, color="ink", taper=0.05, swell=0)
    s.place(general("scheme", hat="hunter", robe="jade"), -70, 250, 0.5)
    paper_label(s, "หนานทิพย์ช้าง", "พรานล่าช้าง บ้านปงยางคก", 120)

def s12(s):  # รับปาก มีข้อแลกเปลี่ยน
    full(s, "dusk")
    box(s, -10, 260, 370, 470, "cream_d", 4)
    for x in (40, 180, 320):
        box(s, x - 8, 260, x + 8, 470, "ochre_d", 3)
    ground(s, 470, "grey")
    person(s, 110, 570, 230, "monk", "give", 1)
    person(s, 260, 570, 250, "hunter", "give", -1)

def s13(s):  # ถ้าชนะ ขอเป็นเจ้าเมือง
    full(s, "jade_d")
    for i in range(7):
        a = -math.pi/2 + (i - 3) * 0.32
        s.line([(180, 520), (180 + 400*math.cos(a), 520 + 400*math.sin(a))], 18, color="jade", taper=0.3)
    s.place(general("shout", hat="hunter", robe="jade"), -140, -30, 0.64)

def s14(s):  # รวบรวมคน 300
    full(s, "sky")
    hills(s, 360, "jade_d", 40)
    ground(s, 400, "grey")
    for row in range(4):
        crowd(s, -10, 370, 440 + row * 55, 80 + row * 22, 9 - row, "hunter", "down", 1, seed=row + 10)
    paper_label(s, "๓๐๐ คน", None, 150)

def s15(s):  # สามร้อยคน vs กำแพงวัด
    full(s, "night")
    s.shape(ellipse(70, 100, 26, 26, 10), "cream", 3)
    chedi(s, 200, 300, 230)
    wall(s, 300, 520, "salmon_d")
    ground(s, 520, "grey_d")
    crowd(s, 20, 340, 600, 45, 14, "hunter", "down", 1, seed=7)

def s16(s):  # ไม่ได้เข้าทางประตู
    full(s, "night")
    wall(s, 200, 470, "salmon_d")
    s.shape([(120, 470), (120, 320), (180, 270), (240, 320), (240, 470)], "ink", 4, smooth=False)
    for x, y in ((140, 340), (140, 400), (220, 340), (220, 400)):
        s.dot(x, y, 5, "ochre")
    person(s, 160, 470, 70, "soldier", "down", 1)
    person(s, 205, 470, 70, "soldier", "down", -1)
    ground(s, 470, "grey_d")
    s.line([(100, 280), (260, 450)], 8, color="red", taper=0.1)
    s.line([(260, 280), (100, 450)], 8, color="red", taper=0.1)

def s17(s):  # มุดท่อระบายน้ำหลังวัด
    full(s, "night")
    wall(s, 120, 470, "salmon_d", cren=True)
    s.shape([(90, 470), (90, 380), (180, 330), (270, 380), (270, 470)], "ink", 4, smooth=False)
    person(s, 180, 468, 110, "hunter", "crawl", 1)
    s.fill([(0, 470), (PW, 470), (PW, PH), (0, PH)], "cobalt_d", smooth=False)
    for i in range(6):
        s.line([(20 + i*60, 500 + (i % 2)*30), (60 + i*60, 503 + (i % 2)*30)], 2.5, color="cream", taper=0.4)
    s.line([(-5, 470), (365, 472)], 4, taper=0.02)

def s18(s):  # ปืนกระบอกเดียว
    full(s, "ink")
    s.shape(ellipse(180, 300, 150, 110, 14), "night", 0)
    gun(s, 50, 430, 330, 220)
    s.line([(95, 385), (130, 362)], 5, color="cream", taper=0.3)
    s.dot(305, 238, 4, "cream")

def s19(s):  # ท้าวมหายศเล่นหมากรุกบนชานวิหาร
    full(s, "night")
    s.shape(ellipse(70, 110, 30, 30, 10), "cream", 3)
    chedi(s, 300, 330, 260)
    box(s, -10, 250, 250, 470, "cobalt", 4)
    for x in (20, 110, 200):
        box(s, x, 260, x + 26, 470, "ochre_d", 3)
    roof(s, 120, 250, 330, 150)
    ground(s, 470, "grey_d")
    s.place(general("neutral"), -60, 330, 0.36)
    box(s, 200, 585, 350, 630, "cream", 4)
    for i in range(1, 6):
        s.line([(200 + i*25, 586), (200 + i*25, 629)], 2, taper=0)
    for x in (225, 275, 315):
        s.dot(x, 600, 7, "ink")

def s20(s):  # ตะโกน ข่าวจากภรรยา
    full(s, "night")
    wall(s, 300, 640, "salmon_d", cren=False)
    s.place(general("shout", hat="hunter", robe="jade"), -200, 110, 0.62)
    s.shape([(205, 110), (345, 100), (350, 210), (270, 205), (240, 240), (245, 205), (210, 210)], "white", 3, smooth=False)
    s.text((278, 140), "ข่าวจาก", 22, "ink")
    s.text((278, 175), "ภรรยาท่าน!", 22, "red")

def s21(s):  # ท้าวมหายศเงยหน้า
    full(s, "night")
    roof(s, 180, 130, 420, 160)
    s.place(general("shock"), -210, -20, 0.78)

def s22(s):  # ปัง!
    full(s, "ink")
    flash(s, 180, 300, 165, "cream")
    flash(s, 180, 300, 95, "fire")
    s.text((180, 305), "ปัง!", 64, "red")

def s23(s):  # กระสุนฝังเสารั้ว
    full(s, "night")
    chedi(s, 230, 520, 470)
    ground(s, 520, "grey_d")
    fence(s, 40, 370, 600, 300, 4, holes=[(150, 400), (150, 440)])
    s.line([(-10, 418), (128, 420)], 4, color="red", taper=0, swell=0, wobble=0.02)
    for i in range(5):
        s.line([(130 - i*18, 405 + i*7), (60 - i*18, 395 + i*12)], 2, color="red", taper=0.6)

def s24(s):  # ทัพลำพูนแตกหนี
    full(s, "dusk")
    for x, y in ((60, 150), (300, 120), (190, 220)):
        flash(s, x, y, 34, "fire")
    wall(s, 300, 440, "salmon_d")
    ground(s, 440, "grey")
    crowd(s, -20, 380, 560, 140, 7, "soldier", "up", -1, seed=5)
    for i in range(6):
        s.line([(330 - i*55, 600), (370 - i*55, 600)], 3, color="ink", taper=0.5)

def s25(s):  # เป็นเจ้าเมือง พญาสุลวะลือไชย
    full(s, "ochre")
    s.shape(ellipse(180, 330, 165, 165, 18), "cream", 4)
    for i in range(12):
        a = math.tau * i / 12
        s.line([(180 + 175*math.cos(a), 330 + 175*math.sin(a)), (180 + 215*math.cos(a), 330 + 215*math.sin(a))], 4, color="ochre_d", taper=0.3)
    s.place(general("neutral", hat="hunter", robe="jade"), -70, 230, 0.5)
    s.shape([(125, 392), (145, 342), (180, 372), (215, 342), (235, 392)], "ochre_d", 3, smooth=False)
    paper_label(s, "พญาสุลวะลือไชย", "เจ้าเมืองลำปาง พ.ศ. ๒๒๗๕", 110)

def s26(s):  # ผังตระกูลเจ้าเจ็ดตน
    full(s, "paper")
    s.shape(ellipse(180, 120, 34, 34, 12), "jade", 4)
    s.text((180, 175), "หนานทิพย์ช้าง", 18, "ink")
    s.line([(180, 190), (180, 245)], 3)
    s.line([(40, 245), (320, 245)], 3)
    for i in range(7):
        x = 40 + i * 46.6
        s.line([(x, 245), (x, 285)], 2.5)
        s.shape(ellipse(x, 300, 15, 15, 10), "ochre", 3)
    for i, n in enumerate(("ณ ลำปาง", "ณ ลำพูน", "ณ เชียงใหม่")):
        s.text((180, 380 + i * 50), n, 30, "ink")
    paper_label(s, "เจ้าเจ็ดตน", None, 590)

def s27(s):  # ป้าย "แม่ทัพพม่า"
    full(s, "grey_d")
    box(s, 35, 140, 325, 400, "white", 5)
    s.text((180, 180), "รอยกระสุน", 26, "ink")
    for i in range(4):
        s.line([(65, 225 + i*30), (295 - (i % 2)*40, 225 + i*30)], 3, color="grey_d", taper=0.1)
    s.line([(65, 352), (295, 352)], 22, color="ochre", taper=0, swell=0, wobble=0)
    s.text((180, 352), "...ยิงแม่ทัพพม่า", 24, "red")

def s28(s):  # นักประวัติศาสตร์แย้ง: ลำพูน
    s04(s, label=False)
    s.line([(110, 355), (150, 315), (190, 355), (150, 395), (110, 355)], 4, color="red", taper=0.02)
    s.text((180, 605), "ไม่ใช่พม่า?", 32, "red")

def s29(s):  # ดอกไม้เงินดอกไม้ทองไปอังวะ
    full(s, "sky")
    hills(s, 420, "jade_d", 40)
    ground(s, 470, "grey")
    for x, c in ((110, "white"), (220, "ochre")):
        box(s, x - 28, 380, x + 28, 430, "ochre_d", 3)
        s.line([(x, 380), (x, 230)], 4)
        for dx, dy in ((-28, 245), (28, 255), (-20, 300), (24, 310), (0, 215), (-30, 345), (28, 350)):
            s.shape(ellipse(x + dx, dy, 15, 12, 8), c, 2)
    crowd(s, 30, 320, 580, 120, 4, "official", "give", 1, seed=2)
    s.text((300, 200), "อังวะ", 26, "ink")
    s.line([(280, 220), (330, 180)], 3, color="red", taper=0.1)

def s30(s):  # ปัจจุบัน: คนก้มดูรู
    full(s, "sky")
    chedi(s, 250, 430, 320)
    ground(s, 470, "grey")
    fence(s, 150, 370, 600, 230, 3, holes=[(150, 440), (150, 470)])
    person(s, 70, 600, 260, "modern", "aim", 1)
    phone(s, 120, 420, 34, 60)

def s31(s):  # callback ECU รู
    s01(s)
    s.text((180, 130), "?", 80, "red")

def s32(s):  # ชื่อเรื่อง
    full(s, "night")
    cloud(s, 70, 160, 26, "grey"); cloud(s, 300, 90, 22, "grey")
    s.shape(ellipse(290, 200, 34, 34, 10), "cream", 3)
    hills(s, 470, "jade_d", 50)
    chedi(s, 180, 520, 360)
    ground(s, 520, "grey_d")
    paper_label(s, "หนานทิพย์ช้าง", "กระสุนนัดเดียวในวัด", 585)

SCENES = [globals()[f"s{i:02d}"] for i in range(1, 33)]

def render_scene(i, w=CW, h=CH, ss=2):
    s0 = Scene(); SCENES[i - 1](s0)
    s = Scene(); s.place(s0, 0, 0, w / PW)
    for j, op in enumerate(s.ops):
        if op[0] == "line":
            s.ops[j] = ("line", op[1], op[2] * STYLES["B"]["lw"] / 0.6 * 0.75, op[3], op[4])
        elif op[0] == "text":
            _, (x, y), t, size, col, anc = op
            s.ops[j] = ("text", (x * w / PW, y * w / PW), t, int(size * w / PW), col, anc)
    img = s.render(w, h, bg="paper", ss=ss, font=FONTB)
    return post(img, "plaster", seed=i)

def contact(out, idx, cols=8, tw=216):
    th = int(tw * 16 / 9)
    rows = (len(idx) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + 12) + 12, rows * (th + 40) + 70), (233, 225, 206))
    d = ImageDraw.Draw(sheet)
    d.text((14, 14), f"ตรวจภาพนิ่งทุกช็อต · หนานทิพย์ช้าง · สไตล์จิตรกรรมล้านนา · {len(idx)} ช็อต", font=ImageFont.truetype(FONTB, 30), fill=(31, 26, 28))
    f = ImageFont.truetype(FONTB, 20)
    for k, i in enumerate(idx):
        x, y = 12 + (k % cols) * (tw + 12), 64 + (k // cols) * (th + 40)
        im = Image.open(f"{out}/s{i:02d}.png").resize((tw, th), Image.LANCZOS)
        sheet.paste(im, (x, y))
        d.text((x, y + th + 6), f"#{i:02d}", font=f, fill=(200, 55, 45))
    sheet.save(f"{out}/sheet.jpg", quality=90)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "scenes"
    os.makedirs(out, exist_ok=True)
    idx = [int(a) for a in sys.argv[2:]] or list(range(1, 33))
    for i in idx:
        render_scene(i).save(f"{out}/s{i:02d}.png")
    contact(out, sorted(int(f[1:3]) for f in os.listdir(out) if f.startswith("s") and f.endswith(".png")))
