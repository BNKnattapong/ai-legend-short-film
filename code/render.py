import os, sys, math, json, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scenes import *

W, H, FPS = 1080, 1920, 30
FONT = "/home/claude/fonts/kanit-600-full.ttf"
FONT2 = "/home/claude/fonts/sarabun-600-full.ttf"
F_SUB = ImageFont.truetype(FONT, 54, layout_engine=ImageFont.Layout.RAQM)
F_LAB = ImageFont.truetype(FONT, 76, layout_engine=ImageFont.Layout.RAQM)
F_LAB2 = ImageFont.truetype(FONT2, 36, layout_engine=ImageFont.Layout.RAQM)
F_TITLE = ImageFont.truetype(FONT, 150, layout_engine=ImageFont.Layout.RAQM)

# scene builders (cached)
_cache = {}
def bg(key):
    if key not in _cache:
        fn = {
            "dusk": lambda: (s_villager_dusk(), None),
            "cave": lambda: s_cave_face(),
            "cave_sealed": lambda: s_cave_face(sealed=True),
            "peak": lambda: s_peak(),
            "peak_sun": lambda: s_peak(mood="sunrise"),
            "cliff": lambda: (s_cliff_close(), None),
            "grandma": lambda: (s_grandma(), None),
            "buddha": lambda: (s_buddha_walk(), None),
            "relic": lambda: (s_cave_glow(), None),
            "treasure": lambda: (s_cave_glow(treasure=True), None),
            "bowls": lambda: (s_cave_glow(bowls=True), None),
            "carry": lambda: (s_carry_bowls(), None),
            "shelf": lambda: (s_shelf(), None),
            "modern": lambda: (s_modern(), None),
            "storm": lambda: s_storm(),
            "monk": lambda: (s_monk_cave(), None),
            "two": lambda: (s_monk_cave(two=True), None),
            "bow": lambda: (s_monk_cave(two=True, bow=True), None),
            "procession": lambda: (s_procession(), None),
            "reliquary": lambda: (s_reliquary(), None),
            "jeep": lambda: (s_jeep(), None),
            "redline": lambda: (s_redline_peak(), None),
        }[key]
        _cache[key] = fn()
    return _cache[key]

C = (0.5, 0.5)
# text | scene | (z0, z1, c0, c1) | extras
SHOTS = [
    dict(t="ถ้วยชามแค่ใบเดียว...", s="dusk", kb=(1.0, 1.12, (0.5, 0.6), (0.52, 0.72))),
    dict(t="ทำให้ถ้ำทั้งถ้ำ|ถูกปิดตายไปตลอดกาล", s="cave", kb=(1.05, 1.1, C, C), anim="rockfall", shake=True, tr="cut"),
    dict(t="เรื่องนี้เกิดขึ้นบนดอยลูกหนึ่ง|ในจังหวัดลำพูน", s="peak", kb=(1.0, 1.06, (0.5, 0.62), (0.5, 0.45))),
    dict(t="ชื่อของมันคือ ดอยงุ้ม", s="peak", kb=(1.06, 1.18, (0.5, 0.45), (0.55, 0.42)), tr="cut",
         label=("ดอยงุ้ม", "ตำบลห้วยยาบ อำเภอบ้านธิ จังหวัดลำพูน", (560, 300))),
    dict(t="คำว่า งุ้ม ในภาษายอง|แปลว่า โค้ง โน้มลง", s="grandma", kb=(1.0, 1.08, (0.45, 0.55), (0.4, 0.6))),
    dict(t="เหมือนภูเขาที่กำลังก้มคำนับ", s="cliff", kb=(1.0, 1.1, (0.5, 0.5), (0.45, 0.4))),
    dict(t="ตำนานพระเจ้าเลียบโลกเล่าว่า|พระพุทธองค์เคยเสด็จมาที่นี่", s="buddha", kb=(1.0, 1.08, (0.45, 0.6), (0.6, 0.6))),
    dict(t="และประทานพระเกศาธาตุ|ไว้ในถ้ำบนดอย", s="relic", kb=(1.12, 1.0, C, C)),
    dict(t="ภายหลังเรียกกันว่า|พระธาตุนมผา", s="relic", kb=(1.0, 1.08, C, (0.5, 0.55)), tr="cut",
         label=("พระธาตุนมผา", "ตามตำนานพระเจ้าเลียบโลก", (540, 360))),
    dict(t="คนเฒ่าคนแก่เล่าว่า|ในถ้ำมีแก้วแหวนเงินทอง", s="treasure", kb=(1.0, 1.1, (0.5, 0.6), (0.5, 0.5))),
    dict(t="รวมถึงถ้วยชามเครื่องใช้", s="bowls", kb=(1.0, 1.08, C, (0.5, 0.55))),
    dict(t="เล่ากันว่า มีชาวบ้าน|นำถ้วยชามในถ้ำไปใช้", s="carry", kb=(1.0, 1.08, (0.5, 0.6), (0.35, 0.65))),
    dict(t="แล้วไม่ได้นำมาคืน", s="shelf", kb=(1.0, 1.16, (0.5, 0.5), (0.5, 0.52))),
    dict(t="ยุคนี้ยืมของแล้วลืมคืน|อย่างมากก็โดนเพื่อนทวง", s="modern", kb=(1.0, 1.06, (0.45, 0.6), (0.55, 0.6)), tr="tear"),
    dict(t="แต่ที่ดอยงุ้ม...|ภูเขาทวงคืนเอง", s="storm", kb=(1.0, 1.1, (0.5, 0.5), (0.5, 0.45)), anim="storm", tr="cut", dmin=3.6),
    dict(t="เกิดอาเพศ|หินถล่มลงมาปิดปากถ้ำ", s="cave", kb=(1.04, 1.1, C, C), anim="rockfall", shake=True, tr="cut"),
    dict(t="ไม่มีใครเข้าไปได้อีกเลย", s="cave_sealed", kb=(1.0, 1.06, C, C), dmin=3.2),
    dict(t="เวลาผ่านไปนาน มีพระธุดงค์รูปหนึ่ง|มาปฏิบัติกัมมัฏฐานที่นี่", s="monk", kb=(1.12, 1.02, (0.5, 0.62), (0.5, 0.6)), tr="tear"),
    dict(t="ท่านคือ ครูบาเจ้าศรีวิชัย", s="monk", kb=(1.02, 1.12, (0.5, 0.6), (0.5, 0.6)), tr="cut",
         label=("ครูบาเจ้าศรีวิชัย", "นักบุญแห่งล้านนา", (540, 330))),
    dict(t="ท่านสั่งเสียครูบาอภิชัย ขาวปี|ศิษย์เอกไว้ว่า", s="two", kb=(1.0, 1.06, (0.5, 0.62), (0.55, 0.62))),
    dict(t="ดอยงุ้มเป็นบุญเขตอันเยี่ยม", s="peak", kb=(1.0, 1.1, (0.5, 0.5), (0.5, 0.42)),
         label=("บุญเขตอันเยี่ยม", "คำสั่งเสียของครูบาเจ้าศรีวิชัย", (540, 340))),
    dict(t="หากละสังขาร|ให้นำอัฐิมาบรรจุไว้ที่นี่", s="bow", kb=(1.0, 1.08, (0.55, 0.62), (0.6, 0.62))),
    dict(t="ปี ๒๔๘๙ ครูบาอภิชัย|และคณะศรัทธาพากันขึ้นดอย", s="procession", kb=(1.1, 1.0, (0.4, 0.75), (0.5, 0.55)),
         label=("พ.ศ. ๒๔๘๙", "ครูบาอภิชัย ขาวปี · ผ้าขาวดวงตา · ชาวบ้านห้วยไซ", (540, 330))),
    dict(t="อัญเชิญอัฐิส่วนหน้าผากของครูบา|มาประดิษฐานบนยอดดอย", s="reliquary", kb=(1.0, 1.1, (0.5, 0.6), (0.5, 0.62))),
    dict(t="ทุกวันนี้ทางขึ้นยังชันมาก|ต้องใช้รถโฟร์วีล หรือเดินเท้า", s="jeep", kb=(1.0, 1.08, (0.45, 0.55), (0.6, 0.45)), tr="tear"),
    dict(t="ลองนึกถึงขบวนเมื่อ ๘๐ ปีก่อน|ที่พาอัฐิขึ้นมาถึงยอดนี้", s="redline", kb=(1.0, 1.04, (0.5, 0.6), (0.5, 0.55)), anim="redline",
         label=("ราว ๘๐ ปีก่อน", "พ.ศ. ๒๔๘๙ ถึง ๒๕๖๙", (300, 1450))),
    dict(t="ภูเขาที่ก้มคำนับลูกนี้|ยังเก็บทั้งพระธาตุ และอัฐิครูบา", s="peak_sun", kb=(1.0, 1.1, (0.5, 0.55), (0.5, 0.45))),
    dict(t="และถ้ำที่ไม่มีใครเปิดได้อีก", s="cave_sealed", kb=(1.0, 1.15, (0.5, 0.55), (0.5, 0.55))),
    dict(t="ส่วนถ้วยใบนั้น...|ป่านนี้ยังไม่มีใครเอามาคืน", s="shelf", kb=(1.1, 1.22, (0.5, 0.52), (0.5, 0.52)), dmin=4.2),
    dict(t="", s="peak_sun", kb=(1.12, 1.0, (0.5, 0.45), C), title=True, dmin=4.5),
]

_VO = json.load(open("durs_vo.json")) if os.path.exists("durs_vo.json") else None
def dur(sh):
    if _VO: return _VO[SHOTS.index(sh)]
    n = len(sh["t"].replace("|", ""))
    return round(max(sh.get("dmin", 2.8), 1.1 + 0.085 * n), 2)

def ease(u): return 0.5 - 0.5 * math.cos(math.pi * min(1, max(0, u)))

# vignette
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.32 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2))[..., None].astype(np.float32)

SUB_CY = 1210  # subtitle centre (px from top of the 1920 frame); episodes can override
def draw_sub(img, text):
    if not text: return
    lines = text.split("|")
    d = ImageDraw.Draw(img, "RGBA")
    boxes = [d.textbbox((0, 0), l, font=F_SUB) for l in lines]
    lh = 76
    tw = max(b[2] - b[0] for b in boxes)
    cx, cy = W / 2, SUB_CY
    top = cy - lh * len(lines) / 2
    pad = 30
    d.rounded_rectangle([cx - tw / 2 - pad, top - 14, cx + tw / 2 + pad, top + lh * len(lines) + 10], 22, fill=(36, 26, 22, 185))
    for i, l in enumerate(lines):
        b = boxes[i]
        x = cx - (b[2] - b[0]) / 2 - b[0]
        y = top + i * lh + (lh - 60) / 2 - 8
        d.text((x, y), l, font=F_SUB, fill=(250, 244, 230))

def make_label(big, small):
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    b1 = tmp.textbbox((0, 0), big, font=F_LAB); b2 = tmp.textbbox((0, 0), small, font=F_LAB2)
    w = max(b1[2] - b1[0], b2[2] - b2[0]) + 80
    h = 190
    im = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 20, w + 18, h + 20], fill=(30, 20, 10, 70))  # shadow
    d.rectangle([10, 10, w + 10, h + 10], fill=(238, 228, 204, 255))
    d.rectangle([10, h + 2, w + 10, h + 10], fill=(168, 46, 36, 255))
    d.text((10 + (w - (b1[2] - b1[0])) / 2 - b1[0], 22), big, font=F_LAB, fill=(56, 40, 30))
    d.text((10 + (w - (b2[2] - b2[0])) / 2 - b2[0], 128), small, font=F_LAB2, fill=(96, 74, 58))
    return im.rotate(-2.0, expand=True, resample=Image.BICUBIC)

def draw_label(img, lab, t):
    big, small, (cx, cy) = lab
    key = big + small
    if key not in _labels: _labels[key] = make_label(big, small)
    im = _labels[key]
    u = (t - 0.35) / 0.3
    if u <= 0: return
    u = min(1, u)
    sc = 0.86 + 0.14 * (1 - (1 - u) ** 3)
    l = im.resize((int(im.width * sc), int(im.height * sc)), Image.BICUBIC)
    if u < 1:
        a = l.getchannel("A").point(lambda v: int(v * u)); l.putalpha(a)
    img.paste(l, (int(cx - l.width / 2), int(cy - l.height / 2)), l)
_labels = {}

TITLE, TITLE_SUB = "ดอยงุ้ม", "ตำบลห้วยยาบ · อำเภอบ้านธิ · ลำพูน"
def draw_title(img, t, d_):
    u = min(1, max(0, (t - 0.5) / 0.8))
    if u <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = int(255 * u)
    b = d.textbbox((0, 0), TITLE, font=F_TITLE)
    x = W / 2 - (b[2] - b[0]) / 2 - b[0]
    d.text((x + 5, 1105), TITLE, font=F_TITLE, fill=(30, 20, 10, int(a * 0.5)))
    d.text((x, 1100), TITLE, font=F_TITLE, fill=(250, 240, 214, a))
    sub = TITLE_SUB
    b = d.textbbox((0, 0), sub, font=F_LAB2)
    d.text((W / 2 - (b[2] - b[0]) / 2 - b[0] + 2, 1312), sub, font=F_LAB2, fill=(30, 20, 10, int(a * 0.5)))
    d.text((W / 2 - (b[2] - b[0]) / 2 - b[0], 1310), sub, font=F_LAB2, fill=(250, 240, 214, a))
    img.paste(lay, (0, 0), lay)

STYLE = None  # optional per-frame restyle: f(img 1080x1920, shot index) -> img (see styles.py)
def frame(i, t):
    sh = SHOTS[i]; D = dur(sh); u = t / D
    base, extra = bg(sh["s"])
    anim = None
    if callable(sh.get("anim")): anim = sh["anim"](extra)
    elif sh.get("anim") == "rockfall": anim = rockfall_anim(extra, seed=i)
    elif sh.get("anim") == "storm": anim = storm_anim()
    elif sh.get("anim") == "redline": anim = redline_anim()
    src = base
    if anim:
        src = base.copy(); anim(src, u, D)
    z0, z1, c0, c1 = sh["kb"]
    e = ease(u)
    z = lerp(z0, z1, e); cx = lerp(c0[0], c1[0], e) * SW; cy = lerp(c0[1], c1[1], e) * SH
    if sh.get("shake") and 0.15 < u < 0.75:
        k = 14 * (1 - (u - 0.15) / 0.6); r = random.Random(int(t * 1000))
        cx += r.uniform(-k, k); cy += r.uniform(-k, k)
    ww, hh = SW / z, SH / z
    cx = min(max(cx, ww / 2), SW - ww / 2); cy = min(max(cy, hh / 2), SH - hh / 2)
    img = src.resize((W, H), Image.BILINEAR, box=(cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2))
    if STYLE: img = STYLE(img, i)
    if sh.get("title"):
        img = Image.blend(img, Image.new("RGB", img.size, (30, 22, 18)), 0.25 * min(1, t / 1.0))
    a = np.asarray(img, np.float32) * VIG
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if sh.get("label"): draw_label(img, sh["label"], t)
    if sh.get("title"): draw_title(img, t, D)
    draw_sub(img, sh["t"])
    if sh.get("title") and t > D - 1.0:
        img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), (t - (D - 1.0)) / 1.0)
    return img

def tear_mask(p, seed):
    r = random.Random(seed)
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    x = lerp(-150, W + 150, p)
    pts = [(x + r.uniform(-40, 40) + (y / H) * 120, y) for y in range(0, H + 60, 60)]
    d.polygon([(-10, 0)] + pts + [(-10, H)], fill=255)
    return m, pts

def apply_transition(img, prev, tr, t):
    if prev is None or tr == "cut": return img
    if tr == "tear":
        T = 0.55
        if t >= T: return img
        p = ease(t / T)
        m, pts = tear_mask(p, 3)
        out = Image.composite(img, prev, m)
        d = ImageDraw.Draw(out)
        d.line(pts, fill=(240, 232, 210), width=16)  # paper edge
        d.line([(x + 8, y) for x, y in pts], fill=(120, 100, 80), width=3)
        return out
    T = 0.25
    if t >= T: return img
    return Image.blend(prev, img, t / T)

def render(only=None):
    os.makedirs("out", exist_ok=True)
    prev = None
    for i, sh in enumerate(SHOTS):
        D = dur(sh); n = int(round(D * FPS))
        fname = f"out/s{i:02d}.mp4"
        if only is not None and i not in only:
            prev = frame(i, (n - 1) / FPS); continue
        tmp = f"out/tmp_{i:02d}.mp4"
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        last = None
        for f in range(n):
            t = f / FPS
            im = frame(i, t)
            im = apply_transition(im, prev, sh.get("tr", "dissolve"), t)
            p.stdin.write(im.tobytes()); last = im
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, fname)
        prev = frame(i, (n - 1) / FPS)
        print(i, D, flush=True)

if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        os.makedirs("stills", exist_ok=True)
        for i in [0, 1, 3, 4, 14, 22, 25, 29]:
            D = dur(SHOTS[i]); frame(i, D * 0.7).save(f"stills/f{i:02d}.jpg", quality=88)
    elif sys.argv[1:] == ["times"]:
        tot = 0
        for i, s in enumerate(SHOTS): tot += dur(s)
        print(tot)
    else:
        render()
