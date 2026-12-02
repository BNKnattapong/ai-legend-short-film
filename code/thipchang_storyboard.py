"""สตอรีบอร์ดสเก็ตช์ — หนานทิพย์ช้าง (วาดด้วย ink.py ทั้งหมด, ยังไม่ใช่ภาพจริง)
รัน: python3 code/thipchang_storyboard.py <outdir>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
import ink
from ink import Scene, ellipse, PAL

PAL.update({"grey": "#CFC6B2", "grey_d": "#9C937F", "red": "#C8372D", "sky": "#B9BFC4"})
FONT = "/usr/share/fonts/opentype/tlwg/Loma.otf"
FONTB = "/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
PW, PH = 360, 640          # ช่องภาพ 9:16

# ---------------- primitives ----------------
def box(s, x0, y0, x1, y1, col, w=3):
    s.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, w, smooth=False)

def fig(s, x, y, h=200, hat="plain", arms="down", col="grey", face=1, back=False, sit=False):
    """คนแบบสเก็ตช์: หัวกลม ตัวเสื้อคลุม แขนตามท่า"""
    r = h * 0.11
    hy = y - h + r
    ny, hip = y - h + 2*r, y - h*0.42
    if sit:
        hip = y - h*0.25
    s.shape([(x - h*0.13, ny + 4), (x + h*0.13, ny + 4), (x + h*0.17, hip), (x - h*0.17, hip)], col, 3, smooth=False)
    if not sit:
        s.line([(x - h*0.07, hip), (x - h*0.1, y)], 3, taper=0.1)
        s.line([(x + h*0.07, hip), (x + h*0.1, y)], 3, taper=0.1)
    else:
        s.line([(x - h*0.15, hip), (x + h*0.15, hip + 6)], 3)
    sh = (x + h*0.12, ny + 12)
    shl = (x - h*0.12, ny + 12)
    A = {
        "down":  [[shl, (x - h*0.2, hip)], [sh, (x + h*0.2, hip)]],
        "up":    [[shl, (x - h*0.28, ny - h*0.2)], [sh, (x + h*0.28, ny - h*0.2)]],
        "point": [[shl, (x - h*0.2, hip)], [sh, (x + h*0.45, ny + 6)]],
        "aim":   [[shl, (x + h*0.25, ny + 20)], [sh, (x + h*0.38, ny + 14)]],
        "give":  [[shl, (x + h*0.25, ny + h*0.25)], [sh, (x + h*0.3, ny + h*0.22)]],
        "crawl": [[shl, (x - h*0.3, y)], [sh, (x + h*0.3, y)]],
    }[arms]
    for a in A:
        s.line(a, 3, taper=0.15)
    s.shape(ellipse(x, hy, r, r * 1.08, 10), "cream", 3)
    if hat == "helmet":
        s.shape([(x - r*1.15, hy), (x - r*0.9, hy - r*0.9), (x, hy - r*1.35), (x + r*0.9, hy - r*0.9), (x + r*1.15, hy)], "grey_d", 3)
    elif hat == "hunter":
        s.line([(x - r, hy - r*0.4), (x + r, hy - r*0.4)], 4, color="red", taper=0.05)
    elif hat == "monk":
        pass
    if not back:
        s.dot(x + face*r*0.35, hy - r*0.05, 2.2, "ink")
        s.dot(x + face*r*0.75, hy - r*0.05, 2.2, "ink") if face else None

def crowd(s, x0, x1, y, h, n, hat="plain", col="grey", arms="down"):
    for i in range(n):
        fig(s, x0 + (x1 - x0) * (i + 0.5) / n, y + (i % 2) * 6, h, hat, arms, col)

def chedi(s, x, y, h, col="ochre"):
    w = h * 0.42
    box(s, x - w, y - h*0.12, x + w, y, col)
    box(s, x - w*0.75, y - h*0.22, x + w*0.75, y - h*0.12, col)
    s.shape([(x - w*0.6, y - h*0.22), (x - w*0.55, y - h*0.45), (x - w*0.3, y - h*0.55), (x + w*0.3, y - h*0.55), (x + w*0.55, y - h*0.45), (x + w*0.6, y - h*0.22)], col, 3)
    s.shape([(x - w*0.12, y - h*0.55), (x, y - h), (x + w*0.12, y - h*0.55)], col, 3, smooth=False)

def fence(s, x0, x1, y, h, n=6, col="grey_d", holes=None):
    s.line([(x0, y - h), (x1, y - h)], 4, taper=0.02)
    s.line([(x0, y - h*0.2), (x1, y - h*0.2)], 3, taper=0.02)
    for i in range(n):
        px = x0 + (x1 - x0) * i / (n - 1)
        box(s, px - 5, y - h - 10, px + 5, y, col, 2)
        s.dot(px, y - h - 14, 6, col)
    if holes:
        for hx, hy in holes:
            s.dot(hx, hy, 5, "ink")

def vihara(s, x, y, w, h, col="grey"):
    box(s, x - w*0.42, y - h*0.45, x + w*0.42, y, col)
    s.shape([(x - w*0.55, y - h*0.4), (x, y - h), (x + w*0.55, y - h*0.4)], "grey_d", 3, smooth=False)
    s.shape([(x - w*0.35, y - h*0.62), (x, y - h*1.05), (x + w*0.35, y - h*0.62)], "grey_d", 3, smooth=False)

def tree(s, x, y, r):
    s.line([(x, y), (x, y - r*1.2)], 4, taper=0.2)
    for dx, dy in ((-r*0.5, -r*1.3), (r*0.5, -r*1.3), (0, -r*1.8)):
        s.shape(ellipse(x + dx, y + dy, r*0.6, r*0.55, 8), "grey", 3)

def ground(s, y, col="grey"):
    s.fill([(0, y), (PW, y), (PW, PH), (0, PH)], col, smooth=False)
    s.line([(-5, y), (PW/2, y + 3), (PW + 5, y)], 3, taper=0.02)

def sky(s, col="sky"):
    s.fill([(0, 0), (PW, 0), (PW, PH), (0, PH)], col, smooth=False)

def gun(s, x0, y0, x1, y1, col="ink"):
    s.line([(x0, y0), (x1, y1)], 6, color=col, taper=0.05, swell=0)
    s.line([(x0, y0), (x0 - 10, y0 + 22)], 9, color="grey_d", taper=0.1)

def flash(s, x, y, r, col="ochre"):
    import math
    pts = []
    for i in range(16):
        a = math.pi * 2 * i / 16
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    s.shape(pts, col, 3, smooth=False)

def arrow(s, pts, col="red"):
    """ลูกศรสีแดง = การเคลื่อนกล้อง / การเคลื่อนไหว"""
    s.line(pts, 3, color=col, taper=0.02, swell=0, wobble=0.05)
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    import math
    a = math.atan2(by - ay, bx - ax)
    for d in (2.6, -2.6):
        s.line([(bx, by), (bx + 16*math.cos(a + d), by + 16*math.sin(a + d))], 3, color=col, taper=0.1)

def frame_box(s, x0, y0, x1, y1):
    """กรอบสีแดง = จุดที่กล้องซูมเข้า"""
    for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        s.line([p, q], 3, color="red", taper=0.05, swell=0)

def phone(s, x, y, w=70, h=130):
    box(s, x - w/2, y - h/2, x + w/2, y + h/2, "ink", 3)
    box(s, x - w/2 + 6, y - h/2 + 12, x + w/2 - 6, y + h/2 - 12, "cream", 2)

def label_card(s, txt, y=95):
    box(s, 30, y - 30, PW - 30, y + 30, "cream", 3)
    s.line([(40, y + 22), (PW - 40, y + 22)], 3, color="red", taper=0.05)
    s.text((PW/2, y - 2), txt, 26, "ink")

def map_lanna(s, hot=None):
    s.shape([(80, 120), (200, 90), (290, 150), (300, 300), (260, 470), (190, 540), (110, 500), (70, 330)], "grey", 4)
    cities = {"เชียงใหม่": (130, 260), "ลำพูน": (160, 330), "ลำปาง": (240, 320), "เชียงราย": (230, 150), "น่าน": (285, 230)}
    for n, (x, y) in cities.items():
        s.dot(x, y, 8, "red" if n == hot else "ink")
        s.text((x, y + 24), n, 18, "ink")

def subtitle_zone(s):
    s.line([(20, 470), (PW - 20, 470)], 1.5, color="grey_d", taper=0, wobble=0)

# ---------------- ช็อต ----------------
def p01(s):  # ECU รูสองรู
    ground(s, 0, "ochre_d")
    box(s, 110, -20, 250, 660, "ochre", 4)
    for y in (230, 300):
        s.shape(ellipse(180, y, 22, 18, 10), "ink", 3)
        s.line([(150, y + 22), (210, y + 26)], 2, color="ochre_d")
    frame_box(s, 140, 190, 220, 340)

def p02(s):  # กระสุน
    sky(s, "grey")
    s.shape(ellipse(180, 260, 40, 26, 12), "grey_d", 4)
    for i in range(4):
        s.line([(60 - i*10, 230 + i*18), (130, 250 + i*6)], 3, color="red", taper=0.6)
    flash(s, 250, 260, 50)

def p03(s):  # WS วัด
    sky(s)
    ground(s, 430, "grey")
    vihara(s, 100, 430, 150, 170)
    chedi(s, 230, 430, 270)
    label_card(s, "วัดพระธาตุลำปางหลวง")
    arrow(s, [(60, 560), (300, 560)])

def p04(s):  # แผนที่ล้านนาแตก
    sky(s, "cream")
    map_lanna(s)
    for a, b in (((130, 260), (160, 330)), ((160, 330), (240, 320)), ((230, 150), (130, 260))):
        s.line([a, b], 4, color="red", taper=0.1, wobble=0.3)
    label_card(s, "พ.ศ. ๒๒๗๕", 60)

def p05(s):  # ขุนนาง 4 คนแย่งกัน
    sky(s, "cream")
    ground(s, 470)
    box(s, 150, 330, 210, 350, "ochre", 3)  # ตราเมือง
    for i, (x, f) in enumerate(((60, 1), (130, 1), (230, -1), (300, -1))):
        fig(s, x, 470, 190, "plain", "point" if f > 0 else "down", "grey", f)
    s.text((180, 200), "ใครคุม?", 30, "red")

def p06(s):  # ทัพลำพูนเข้าวัด
    sky(s)
    ground(s, 450)
    box(s, 210, 250, 340, 450, "grey", 3)
    s.shape([(250, 450), (250, 340), (275, 310), (300, 340), (300, 450)], "ink", 3, smooth=False)
    crowd(s, 20, 220, 450, 130, 5, "helmet", "grey_d")
    s.line([(40, 320), (40, 220)], 3)
    s.fill([(40, 220), (90, 235), (40, 255)], "red", smooth=False)
    arrow(s, [(40, 540), (240, 540)])

def p07(s):  # เก็บส่วยด้วยดาบ
    sky(s, "cream")
    ground(s, 470)
    fig(s, 110, 470, 230, "helmet", "point", "grey_d", 1)
    s.line([(205, 290), (290, 250)], 5, color="ink", taper=0.3)
    fig(s, 270, 470, 150, "plain", "up", "grey", -1)
    fig(s, 330, 470, 110, "plain", "down", "grey", 1, back=True)

def p08(s):  # ยุคนี้: บ่นลงโซเชียล
    sky(s, "cream")
    phone(s, 180, 260, 150, 270)
    s.text((180, 220), "แพงไป!", 28, "red")
    s.text((180, 270), "ไลก์ 12", 20, "grey_d")
    fig(s, 180, 640, 260, "plain", "give", "jade", 1, back=True)

def p09(s):  # ยุคนั้นไม่มีใครกล้าบ่น
    sky(s, "grey_d")
    ground(s, 470, "grey")
    crowd(s, 30, 330, 470, 140, 5, "plain", "grey", "down")
    s.line([(40, 320), (320, 320)], 3, color="red", taper=0.1)
    s.text((180, 300), "...", 40, "cream")

def p10(s):  # เจ้าอาวาสเดินไปหาพราน
    sky(s)
    ground(s, 460)
    box(s, 230, 330, 330, 460, "grey", 3)
    s.shape([(215, 340), (280, 270), (345, 340)], "grey_d", 3, smooth=False)
    fig(s, 110, 460, 190, "monk", "down", "ochre", 1)
    arrow(s, [(60, 520), (210, 520)])

def p11(s):  # แนะนำตัว หนานทิพย์ช้าง
    sky(s, "jade_d")
    fig(s, 180, 700, 520, "hunter", "down", "jade", 1)
    gun(s, 270, 640, 300, 230)
    label_card(s, "หนานทิพย์ช้าง")

def p12(s):  # รับปาก
    sky(s, "cream")
    ground(s, 470)
    fig(s, 110, 470, 200, "monk", "give", "ochre", 1)
    fig(s, 260, 470, 220, "hunter", "give", "jade", -1)

def p13(s):  # ขอเป็นเจ้าเมือง
    sky(s, "jade_d")
    fig(s, 180, 700, 560, "hunter", "point", "jade", 1)
    s.text((180, 110), "ขอเป็นเจ้าเมือง", 30, "ochre")

def p14(s):  # รวบรวม 300 คน
    sky(s)
    ground(s, 400)
    for row in range(3):
        crowd(s, 10, 350, 420 + row * 70, 90 + row * 20, 7 - row, "hunter", "jade_d")
    label_card(s, "๓๐๐ คน")

def p15(s):  # 300 vs กำแพงวัด
    sky(s, "grey_d")
    ground(s, 520, "grey")
    box(s, -10, 300, 370, 520, "grey", 4)
    for x in range(0, 360, 50):
        box(s, x, 280, x + 30, 300, "grey", 3)
    chedi(s, 180, 300, 200)
    crowd(s, 40, 320, 600, 50, 10, "hunter", "jade_d")
    s.text((180, 120), "?", 70, "red")

def p16(s):  # ไม่ได้เข้าทางประตู
    sky(s, "grey_d")
    ground(s, 470, "grey")
    box(s, 90, 220, 270, 470, "grey", 4)
    s.shape([(140, 470), (140, 320), (180, 280), (220, 320), (220, 470)], "ink", 3, smooth=False)
    s.line([(110, 260), (250, 440)], 8, color="red", taper=0.1)
    s.line([(250, 260), (110, 440)], 8, color="red", taper=0.1)

def p17(s):  # มุดท่อระบายน้ำ
    sky(s, "grey_d")
    box(s, -10, 160, 370, 470, "grey", 4)
    s.shape([(110, 470), (110, 380), (180, 330), (250, 380), (250, 470)], "ink", 4, smooth=False)
    fig(s, 180, 470, 120, "hunter", "crawl", "jade", 1)
    s.fill([(0, 470), (PW, 470), (PW, PH), (0, PH)], "cobalt_d", smooth=False)
    arrow(s, [(60, 560), (300, 560)])

def p18(s):  # ปืนกระบอกเดียว
    sky(s, "ink")
    gun(s, 40, 420, 330, 240, "ochre")
    s.line([(80, 370), (110, 355)], 4, color="cream")

def p19(s):  # ท้าวมหายศเล่นหมากรุก
    sky(s, "cream")
    vihara(s, 180, 330, 360, 280, "grey")
    s.fill([(0, 470), (PW, 470), (PW, PH), (0, PH)], "grey", smooth=False)
    fig(s, 110, 500, 210, "helmet", "give", "salmon", 1, sit=True)
    box(s, 170, 440, 260, 470, "cream", 3)
    for i in range(1, 4):
        s.line([(170 + i*22, 440), (170 + i*22, 470)], 2, taper=0)
    fig(s, 310, 500, 170, "helmet", "down", "grey_d", -1, sit=True)

def p20(s):  # ตะโกนข่าวจากภรรยา
    sky(s, "grey")
    fig(s, 120, 720, 520, "hunter", "point", "jade", 1)
    s.shape([(210, 110), (340, 110), (340, 200), (260, 200), (235, 230), (240, 200), (210, 200)], "cream", 3, smooth=False)
    s.text((275, 140), "ข่าวจาก", 20, "ink")
    s.text((275, 172), "ภรรยา!", 20, "ink")

def p21(s):  # ท้าวมหายศเงยหน้า
    sky(s, "cream")
    fig(s, 180, 760, 600, "helmet", "down", "salmon", -1)
    s.text((80, 120), "หือ?", 34, "red")

def p22(s):  # ปัง!
    sky(s, "ink")
    flash(s, 180, 300, 150, "ochre")
    s.text((180, 300), "ปัง!", 60, "red")

def p23(s):  # วิถีกระสุน → รั้ว
    sky(s, "cream")
    ground(s, 470)
    fence(s, 200, 350, 470, 150, 4, holes=[(250, 360), (250, 385)])
    chedi(s, 300, 310, 180)
    s.line([(10, 370), (250, 372)], 3, color="red", taper=0, swell=0, wobble=0.02)
    frame_box(s, 220, 330, 285, 410)

def p24(s):  # ทัพแตก
    sky(s, "salmon")
    ground(s, 460, "grey")
    crowd(s, 40, 330, 460, 120, 6, "helmet", "grey_d", "up")
    for x in (60, 300):
        flash(s, x, 150, 35)
    arrow(s, [(300, 530), (60, 530)])

def p25(s):  # เป็นเจ้าเมือง
    sky(s, "ochre")
    s.shape(ellipse(180, 260, 150, 150, 16), "cream", 3)
    fig(s, 180, 640, 460, "hunter", "down", "jade", 1)
    s.shape([(135, 190), (150, 145), (180, 170), (210, 145), (225, 190)], "ochre_d", 3, smooth=False)
    label_card(s, "พญาสุลวะลือไชย", 560)

def p26(s):  # ผังตระกูล เจ้าเจ็ดตน
    sky(s, "cream")
    s.dot(180, 110, 18, "jade")
    s.line([(180, 128), (180, 220)], 3)
    s.line([(50, 220), (310, 220)], 3)
    for i in range(7):
        x = 50 + i * 43
        s.line([(x, 220), (x, 260)], 2)
        s.dot(x, 275, 13, "ochre")
    for i, n in enumerate(("ณ ลำปาง", "ณ ลำพูน", "ณ เชียงใหม่")):
        s.text((180, 360 + i * 45), n, 26, "ink")

def p27(s):  # ป้าย "ยิงแม่ทัพพม่า"
    sky(s, "grey")
    box(s, 40, 160, 320, 380, "cream", 4)
    for i in range(5):
        s.line([(70, 200 + i*30), (290 - (i % 2)*40, 200 + i*30)], 3, color="grey_d", taper=0.1)
    s.line([(70, 300), (290, 300)], 10, color="ochre", taper=0, swell=0)
    s.text((180, 340), "...แม่ทัพพม่า", 24, "red")

def p28(s):  # นักประวัติศาสตร์แย้ง
    sky(s, "cream")
    map_lanna(s, hot="ลำพูน")
    s.line([(115, 330), (160, 290), (205, 330), (160, 370), (115, 330)], 4, color="red", taper=0.02)
    s.text((180, 600), "ไม่ใช่พม่า?", 30, "red")

def p29(s):  # ส่งดอกไม้เงินดอกไม้ทองไปอังวะ
    sky(s, "grey")
    for x, c in ((130, "cream_d"), (230, "ochre")):
        box(s, x - 30, 380, x + 30, 440, "grey_d", 3)
        s.line([(x, 380), (x, 250)], 4)
        for dx, dy in ((-30, 260), (30, 270), (-20, 310), (25, 320), (0, 235)):
            s.shape(ellipse(x + dx, dy, 18, 14, 8), c, 2)
    arrow(s, [(60, 520), (300, 520)])
    s.text((180, 580), "ไปถวายอังวะ", 24, "ink")

def p30(s):  # ปัจจุบัน: คนดูรู
    sky(s)
    ground(s, 470)
    fence(s, 120, 350, 470, 170, 4, holes=[(197, 340), (197, 362)])
    fig(s, 80, 470, 230, "plain", "aim", "jade", 1)
    phone(s, 140, 300, 40, 70)

def p31(s):  # callback ECU รู
    p01(s)
    s.text((180, 120), "?", 70, "red")

def p32(s):  # ชื่อเรื่อง
    sky(s, "cobalt_d")
    chedi(s, 180, 520, 380, "ochre")
    s.shape(ellipse(290, 120, 35, 35, 10), "cream", 3)
    s.text((180, 580), "หนานทิพย์ช้าง", 40, "cream")

# ---------------- ตารางช็อต (ซับ = เสียงพากย์ 1 บรรทัด) ----------------
SHOTS = [
    # (ขนาดภาพ, การเคลื่อนไหว, ซับ, ป้าย, ฟังก์ชัน)
    ("ECU", "ดันเข้าช้า ๆ", "รูเล็ก ๆ สองรูบนรั้ววัดนี้… เปลี่ยนเจ้าเมืองลำปางทั้งเมือง", "", p01),
    ("CU", "สั่น + แฟลช", "เพราะกระสุนนัดเดียว ที่ยิงกันกลางวัด", "", p02),
    ("WS", "แพนขวา", "ที่นี่คือวัดพระธาตุลำปางหลวง อำเภอเกาะคา จังหวัดลำปาง", "วัดพระธาตุลำปางหลวง / อ.เกาะคา จ.ลำปาง", p03),
    ("MAP", "เส้นแดงวิ่ง", "ปี พ.ศ. ๒๒๗๕ ล้านนาแตกเป็นเมืองเล็กเมืองน้อย ต่างเมืองต่างรบกัน", "พ.ศ. ๒๒๗๕", p04),
    ("MS", "สลับหน้า", "ลำปางตอนนั้นไม่มีเจ้าเมือง มีแต่ขุนนางสี่คนที่แย่งกันคุม", "", p05),
    ("WS", "ทัพเดินเข้าเฟรม", "แล้วทัพจากลำพูน นำโดยท้าวมหายศ ก็ยกมาตั้งค่ายในวัดนี้", "ท้าวมหายศ", p06),
    ("MS", "ดาบตวัด", "เก็บส่วยด้วยดาบ ชาวบ้านทิ้งเรือนหนีเข้าป่า", "", p07),
    ("CU", "ปัจจุบัน · เด้งไลก์", "ยุคนี้ ถ้าโดนเก็บค่าที่จอดแพง อย่างมากก็บ่นลงโซเชียล", "", p08),
    ("WS", "นิ่ง เงียบ", "แต่ยุคนั้น… ไม่มีใครกล้าแม้แต่จะบ่น", "", p09),
    ("WS", "เดินจากซ้าย", "จนเจ้าอาวาสวัดชมพู เดินไปหาชายคนหนึ่ง ที่บ้านปงยางคก", "บ้านปงยางคก", p10),
    ("MCU", "ดันเข้า", "เขาคือหนานทิพย์ช้าง พรานล่าช้าง อายุเกือบหกสิบปี", "หนานทิพย์ช้าง", p11),
    ("2-SHOT", "นิ่ง", "หนานทิพย์ช้างรับปาก… แต่มีข้อแลกเปลี่ยนหนึ่งข้อ", "", p12),
    ("CU", "ซูมเร็ว", "ถ้าชนะ… ขอเป็นเจ้าเมืองลำปาง", "", p13),
    ("WS", "คนทยอยเข้าเฟรม", "เขารวบรวมคนได้ราวสามร้อยคน", "๓๐๐ คน", p14),
    ("WS", "ดึงออก", "แต่สามร้อยคน จะบุกเข้าค่ายที่ล้อมด้วยกำแพงวัดได้ยังไง", "", p15),
    ("MS", "กากบาทแดงขีด", "ตำนานเล่าว่า เขาไม่ได้เข้าทางประตู", "", p16),
    ("MS", "คลานผ่านเฟรม", "แต่มุดเข้าทางท่อระบายน้ำหลังวัด", "", p17),
    ("ECU", "ไฟวิบ", "พร้อมปืนเพียงกระบอกเดียว", "", p18),
    ("WS", "แพนช้า", "ข้างใน ท้าวมหายศกำลังนั่งเล่นหมากรุก อยู่บนชานวิหาร", "", p19),
    ("MS", "สั่นเบา", "หนานทิพย์ช้างตะโกนว่า มีข่าวจากภรรยาของท่าน", "", p20),
    ("CU", "หันหน้า", "ท้าวมหายศเงยหน้าขึ้นมาขานรับ…", "", p21),
    ("FX", "แฟลชขาว + สั่น", "ปัง!", "", p22),
    ("CU", "เส้นกระสุนวิ่ง", "ตำนานเล่าว่า กระสุนทะลุโคนขา ไปฝังในเสารั้วทองเหลือง", "", p23),
    ("WS", "สั่น + ไฟวาบ", "คนของเขาข้างนอกยิงกระหน่ำเข้ามา ทัพลำพูนแตกหนีกลับบ้าน", "", p24),
    ("MS", "แสงขึ้น", "พรานล่าช้าง ได้เป็นเจ้าเมืองลำปางจริง ๆ ชื่อพญาสุลวะลือไชย", "พญาสุลวะลือไชย", p25),
    ("GFX", "ผังวาดทีละเส้น", "หลานของเขาคือต้นตระกูลเจ้าเจ็ดตน ณ ลำปาง ณ ลำพูน ณ เชียงใหม่", "เจ้าเจ็ดตน", p26),
    ("CU", "ไฮไลต์วิ่ง", "หลายป้ายเล่าว่า เขายิงแม่ทัพพม่า กู้เมืองจากพม่า", "", p27),
    ("MAP", "วงแดงลำพูน", "แต่นักประวัติศาสตร์บางคนแย้งว่า ท้าวมหายศมาจากลำพูน ไม่ใช่แม่ทัพพม่า", "", p28),
    ("MS", "ขบวนเลื่อนขวา", "และงานแรกของเจ้าเมืองใหม่ คือส่งดอกไม้เงินดอกไม้ทอง ไปถวายพม่า", "", p29),
    ("WS", "ปัจจุบัน", "ทุกวันนี้ คนมาวัดนี้ยังก้มลงดูรูสองรูนั้น", "", p30),
    ("ECU", "ดันเข้า·วนกลับ", "รูที่บอกว่ามีคนยิง… แต่ไม่ได้บอกว่าเขาสู้กับใคร", "", p31),
    ("TITLE", "ค้าง 4.5 วิ", "—", "หนานทิพย์ช้าง · กระสุนนัดเดียวในวัด", p32),
]

def est(sub):
    return 4.5 if sub == "—" else round(0.3 + len(sub) / 11.5 + 0.6, 1)

def wrap(d, text, font, width):
    """ตัดบรรทัดภาษาไทยตามความกว้าง (ตัดที่ช่องว่างก่อน แล้วค่อยตัดตามตัวอักษร)"""
    lines, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=font) > width:
            sp = cur.rfind(" ")
            if sp > 0:
                lines.append(cur[:sp]); cur = cur[sp+1:] + ch
            else:
                lines.append(cur); cur = ch
        else:
            cur += ch
    if cur: lines.append(cur)
    return lines

def make_pages(out, per_page=8, cols=4):
    os.makedirs(out, exist_ok=True)
    gap, th, head = 28, 230, 110
    pages = [SHOTS[i:i+per_page] for i in range(0, len(SHOTS), per_page)]
    t = 0.0
    starts = []
    for sz, mv, sub, lab, fn in SHOTS:
        starts.append(t); t += est(sub)
    total = t
    k = 0
    for pi, page in enumerate(pages):
        rows = (len(page) + cols - 1) // cols
        W = cols * PW + (cols + 1) * gap
        H = head + rows * (PH + th + gap) + gap
        img = Image.new("RGB", (W, H), ink.hex2rgb("#E9E1CE"))
        d = ImageDraw.Draw(img)
        fB = ImageFont.truetype(FONTB, 40); fb = ImageFont.truetype(FONTB, 24)
        f = ImageFont.truetype(FONT, 23); fs = ImageFont.truetype(FONT, 20)
        d.text((gap, 30), f"STORYBOARD · หนานทิพย์ช้าง · หน้า {pi+1}/{len(pages)}", font=fB, fill=ink.hex2rgb(PAL["ink"]))
        d.text((W - gap, 45), f"{len(SHOTS)} ช็อต · ~{int(total//60)}:{int(total%60):02d} นาที · สเก็ตช์ ไม่ใช่ภาพจริง", font=fs, fill=ink.hex2rgb(PAL["grey_d"]), anchor="ra")
        for j, (sz, mv, sub, lab, fn) in enumerate(page):
            x = gap + (j % cols) * (PW + gap)
            y = head + (j // cols) * (PH + th + gap)
            s = Scene(); fn(s)
            panel = s.render(PW, PH, bg="paper", ss=2, font=FONTB)
            img.paste(panel, (x, y))
            d.rectangle([x, y, x + PW - 1, y + PH - 1], outline=ink.hex2rgb(PAL["ink"]), width=3)
            # แถบซับจำลอง (ตำแหน่งซับจริง ~60% ความสูง)
            d.rectangle([x + 20, y + int(PH*0.72), x + PW - 20, y + int(PH*0.72) + 4], fill=ink.hex2rgb(PAL["grey_d"]))
            ty = y + PH + 10
            d.text((x, ty), f"#{k+1:02d}", font=fb, fill=ink.hex2rgb(PAL["red"]))
            d.text((x + 62, ty + 3), f"{sz} · {mv} · {starts[k]:.0f}s +{est(sub)}s", font=fs, fill=ink.hex2rgb(PAL["grey_d"]))
            ly = ty + 36
            for ln in wrap(d, sub, f, PW)[:4]:
                d.text((x, ly), ln, font=f, fill=ink.hex2rgb(PAL["ink"])); ly += 31
            if lab:
                for ln in wrap(d, "ป้าย: " + lab, fs, PW)[:2]:
                    d.text((x, ly + 4), ln, font=fs, fill=ink.hex2rgb(PAL["red"])); ly += 26
            k += 1
        img.save(f"{out}/storyboard_p{pi+1}.png")
    return total

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "storyboard"
    print("total", make_pages(out))
