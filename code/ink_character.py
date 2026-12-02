"""ตัวละคร: แม่ทัพเฝ้าด่าน — สร้างจากจุดล้วน, สลับสีหน้าได้"""
from ink import Scene, ellipse

EXPR = {
    #          คิ้วด้านใน  ขนาดตา  ปาก
    "neutral": dict(brow=0,   eye=1.0, mouth="flat"),
    "angry":   dict(brow=26,  eye=0.85, mouth="grit"),
    "shock":   dict(brow=-28, eye=1.35, mouth="o"),
    "scheme":  dict(brow=14,  eye=0.7, mouth="smirk"),
    "shout":   dict(brow=30,  eye=1.1, mouth="shout"),
    "sad":     dict(brow=-18, eye=0.9, mouth="down"),
}

def general(expr="neutral", body=True, hat="helmet", robe="cobalt"):
    e = EXPR[expr]
    s = Scene()
    if body:
        _body(s, robe, hat)
    _head(s, expr, e, hat)
    return s

def _body(s, robe="cobalt", hat="helmet"):
    # ลำตัว: เสื้อคลุมโคบอลต์
    s.shape([(230, 1200), (270, 860), (360, 740), (640, 740), (730, 860), (770, 1200)], robe, 7, smooth=False,
            shade=([(520, 760), (640, 740), (730, 860), (770, 1200), (580, 1200)], robe + "_d"))
    if hat != "helmet":  # พราน: ผ้าคาดเฉียง แทนเกราะ
        s.shape([(360, 760), (420, 745), (650, 1180), (590, 1200)], "cream_d", 5, smooth=False)
        return
    # เกราะอกสีโอ๊คเกอร์ + หมุด
    s.shape([(375, 790), (625, 790), (650, 1010), (350, 1010)], "ochre", 6, smooth=False)
    for i in range(5):
        for j in range(3):
            s.dot(405 + i*48, 830 + j*62, 7, "cream")
    s.line([(500, 795), (500, 1005)], 4, taper=0.1)

def _head(s, expr, e, hat="helmet"):
    # คอ + ปกเสื้อครีม
    s.shape([(445, 640), (555, 640), (560, 760), (440, 760)], "salmon_d", 5, smooth=False)
    s.shape([(380, 745), (500, 800), (620, 745), (600, 785), (500, 840), (400, 785)], "cream", 6, smooth=False)
    # หู
    s.shape(ellipse(335, 500, 32, 48, 8), "salmon", 6)
    s.shape(ellipse(665, 500, 32, 48, 8), "salmon", 6)
    # หน้า (กรามใหญ่) + เงาครึ่งซีก
    face = [(500, 330), (620, 360), (665, 470), (660, 580), (610, 665), (500, 700), (390, 665), (340, 580), (335, 470), (380, 360)]
    s.shape(face, "salmon", 7, shade=([(575, 345), (622, 362), (663, 470), (658, 580), (612, 662), (550, 692), (605, 565), (612, 450)], "salmon_d"))
    if hat == "hunter":  # ผมมวย + ผ้าคาดหัวแดง
        s.shape([(335, 470), (345, 370), (420, 315), (500, 300), (580, 315), (655, 370), (665, 470), (600, 420), (500, 400), (400, 420)], "ink", 6)
        s.shape(ellipse(500, 285, 55, 40, 10), "ink", 6)
        s.shape([(330, 430), (500, 410), (670, 430), (668, 462), (500, 444), (332, 462)], "red", 5, smooth=False)
        s.line([(660, 445), (720, 500), (700, 560)], 10, color="red", taper=0.5)
    else:
        # หมวกเกราะ: โดม + ปีกหมวก + ยอดแหลม
        s.shape([(330, 430), (345, 330), (420, 255), (500, 235), (580, 255), (655, 330), (670, 430)], "cobalt", 7)
        s.line([(420, 300), (440, 400)], 4, color="cobalt_d", taper=0.3)
        s.line([(580, 300), (560, 400)], 4, color="cobalt_d", taper=0.3)
        s.shape([(300, 430), (500, 395), (700, 430), (705, 470), (500, 440), (295, 470)], "ochre", 6, smooth=False)
        for i in range(7):
            s.dot(345 + i*52, 434 + abs(i-3)*3, 8, "cream")
        s.line([(500, 238), (497, 160), (505, 110)], 9, taper=0.6, swell=0.2)
        s.dot(500, 238, 14, "ochre")

    # คิ้ว (มุมตามอารมณ์)
    b = e["brow"]
    s.line([(395, 500 - b*0.2), (435, 492), (470, 500 + b*0.6)], 13, taper=0.35, swell=0.5)
    s.line([(605, 500 - b*0.2), (565, 492), (530, 500 + b*0.6)], 13, taper=0.35, swell=0.5)
    # ตา
    k = e["eye"]
    for cx in (440, 560):
        s.shape(ellipse(cx, 535, 26*k, 17*k, 10), "cream", 4)
        s.dot(cx + (6 if expr == "scheme" else 0), 537, 8*min(k, 1.1), "ink")
    if expr == "scheme":  # หรี่ตา: เปลือกตาบน
        for cx in (440, 560):
            s.line([(cx-30, 528), (cx, 522), (cx+30, 528)], 6, taper=0.2)
    # จมูก
    s.line([(500, 545), (488, 595), (505, 610), (522, 600)], 6, taper=0.3)
    # ปาก
    m = e["mouth"]
    if m == "flat":
        s.line([(462, 652), (500, 648), (538, 652)], 6)
    elif m == "down":
        s.line([(460, 662), (500, 648), (540, 662)], 6)
    elif m == "smirk":
        s.line([(462, 652), (505, 654), (545, 636)], 6)
    elif m == "grit":
        s.shape([(452, 640), (548, 640), (540, 670), (460, 670)], "cream", 5, smooth=False)
        for x in (476, 500, 524):
            s.line([(x, 642), (x, 668)], 3, taper=0)
    elif m == "o":
        s.shape(ellipse(500, 660, 18, 26, 10), "ink", 5)
    elif m == "shout":
        s.shape([(445, 635), (555, 635), (540, 690), (500, 700), (460, 690)], "ink", 5)
        s.fill([(470, 680), (530, 680), (500, 696)], "salmon_d")
        s.fill([(452, 638), (548, 638), (544, 650), (456, 650)], "cream", smooth=False)
    # หนวด + เครา
    s.line([(497, 628), (460, 625), (430, 645), (418, 680)], 11, taper=0.45, swell=0.6)
    s.line([(503, 628), (540, 625), (570, 645), (582, 680)], 11, taper=0.45, swell=0.6)
    s.line([(500, 690), (496, 730), (502, 760)], 9, taper=0.5)
    # ริ้วรอยแก้ม
    s.line([(395, 585), (408, 620)], 4, taper=0.5)
    s.line([(605, 585), (592, 620)], 4, taper=0.5)
