"""ชีตเทียบสไตล์ภาพ — หนานทิพย์ช้าง: 3 ช็อตตัวแทน × 6 สไตล์ (วาดด้วยโค้ดทั้งหมด)
รัน: python3 code/thipchang_styles.py <outdir>
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import ink
from ink import Scene, ellipse, PAL
from ink_character import general
import styles as ST

FONTB = "/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
BASE = dict(PAL)

# ---------- สไตล์ = พาเลต (สลับทั้งชุด) + ความหนาเส้น + ฟิลเตอร์หลัง render ----------
STYLES = {
    "A": dict(name="ลายหมึกการ์ตูน", note="แบบคลิปต้นฉบับ · 5 สีล็อก · เส้นหนาบาง", lw=1.0, post=None, pal={}),
    "B": dict(name="จิตรกรรมล้านนา", note="สีดิน ผนังปูน เส้นน้ำตาล · เข้ากับตอนเก่า", lw=0.6, post="plaster", pal={
        "cobalt": "#5D6F7E", "cobalt_d": "#475764", "salmon": "#D9A27C", "salmon_d": "#B9805E",
        "cream": "#EFDDB4", "cream_d": "#D8C08F", "ochre": "#C8963E", "ochre_d": "#9E7430",
        "jade": "#7D8C5A", "jade_d": "#5F6C43", "ink": "#4A2E1E", "paper": "#E9D6AC",
        "grey": "#CDB991", "grey_d": "#A38D66", "red": "#A4432E", "sky": "#C9C4AE"}),
    "C": dict(name="ภาพพิมพ์แกะไม้", note="3 สี ดำ-แดง-กระดาษ · เส้นหนา เนื้อไม้", lw=1.5, post="woodcut", pal={
        "cobalt": "#1E1A1A", "cobalt_d": "#1E1A1A", "salmon": "#E9DFC8", "salmon_d": "#C23B26",
        "cream": "#E9DFC8", "cream_d": "#C23B26", "ochre": "#C23B26", "ochre_d": "#8E2A1B",
        "jade": "#1E1A1A", "jade_d": "#1E1A1A", "ink": "#141010", "paper": "#E9DFC8",
        "grey": "#E9DFC8", "grey_d": "#1E1A1A", "red": "#C23B26", "sky": "#E9DFC8"}),
    "D": dict(name="เงาหุ่นหนัง", note="เงาดำบนฟ้าสนธยา · อารมณ์ตำนาน", lw=0.0, post="dusk", pal={
        k: "#1A1416" for k in ("cobalt", "cobalt_d", "salmon", "salmon_d", "jade", "jade_d", "ink",
                                "grey", "grey_d", "ochre_d", "cream_d", "red")} | {
        "cream": "#F6D27A", "ochre": "#2A1C18", "paper": "#E98A3C", "sky": "#E98A3C"}),
    "E": dict(name="พิกเซลอาร์ต", note="กริด 8px · เกมย้อนยุค · มีโค้ดอยู่แล้ว", lw=1.0, post="pixel", pal={}),
    "F": dict(name="คอมิกฮาล์ฟโทน", note="ขาวดำ + จุดสกรีน + แดงเน้น · ระทึก", lw=1.2, post="halftone", pal={
        "cobalt": "#3B3B3B", "cobalt_d": "#262626", "salmon": "#D9D4CC", "salmon_d": "#A9A39A",
        "cream": "#F3F0EA", "cream_d": "#BDB8AF", "ochre": "#8D8D8D", "ochre_d": "#5E5E5E",
        "jade": "#6E6E6E", "jade_d": "#4A4A4A", "ink": "#0E0E0E", "paper": "#F3F0EA",
        "grey": "#BDBDBD", "grey_d": "#7A7A7A", "red": "#D52B1E", "sky": "#CFCFCF"}),
}
BASE.update({"grey": "#CFC6B2", "grey_d": "#9C937F", "red": "#C8372D", "sky": "#2B3F6E"})

PW, PH = 360, 640

def box(s, x0, y0, x1, y1, col, w=4):
    s.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, w, smooth=False)

def full(s, col):
    s.fill([(0, 0), (PW, 0), (PW, PH), (0, PH)], col, smooth=False)

def chedi(s, x, y, h, col="ochre"):
    w = h * 0.42
    box(s, x - w, y - h*0.12, x + w, y, col)
    box(s, x - w*0.75, y - h*0.22, x + w*0.75, y - h*0.12, col)
    s.shape([(x - w*0.6, y - h*0.22), (x - w*0.55, y - h*0.45), (x - w*0.3, y - h*0.55), (x + w*0.3, y - h*0.55), (x + w*0.55, y - h*0.45), (x + w*0.6, y - h*0.22)], col, 4)
    s.shape([(x - w*0.12, y - h*0.55), (x - w*0.03, y - h), (x + w*0.03, y - h), (x + w*0.12, y - h*0.55)], col, 4, smooth=False)
    for i in range(3):
        s.line([(x - w*0.1, y - h*(0.62 + i*0.08)), (x + w*0.1, y - h*(0.62 + i*0.08))], 3, color=col + "_d", taper=0.1)

def tree(s, x, y, r, col="jade_d"):
    s.line([(x, y), (x + 4, y - r*1.3)], 7, color="ink", taper=0.3)
    for dx, dy, rr in ((-r*0.55, -r*1.35, 0.6), (r*0.55, -r*1.3, 0.6), (0, -r*1.9, 0.7)):
        s.shape(ellipse(x + dx, y + dy, r*rr, r*rr*0.85, 9), col, 4)

def roof(s, x, y, w, h, col="cobalt_d"):
    for i, (ww, hh) in enumerate(((1.0, 0.0), (0.72, 0.42))):
        y0 = y - h*hh
        s.shape([(x - w*ww/2, y0), (x, y0 - h*0.55), (x + w*ww/2, y0), (x + w*ww/2 - 20, y0 + 18), (x - w*ww/2 + 20, y0 + 18)], col, 4, smooth=False)
        s.line([(x + w*ww/2, y0), (x + w*ww/2 + 14, y0 - 22)], 5, color="ochre", taper=0.4)
        s.line([(x - w*ww/2, y0), (x - w*ww/2 - 14, y0 - 22)], 5, color="ochre", taper=0.4)

# ---------- 3 ช็อตตัวแทน ----------
def shot_hunter(s):  # #11 หนานทิพย์ช้าง พรานล่าช้าง
    full(s, "sky")
    s.shape(ellipse(270, 150, 60, 60, 12), "cream", 4)
    for x, y, r in ((40, 420, 70), (320, 400, 80), (180, 360, 55)):
        tree(s, x, y, r)
    s.fill([(0, 430), (PW, 410), (PW, PH), (0, PH)], "jade_d", smooth=False)
    s.line([(300, 640), (322, 170)], 9, color="ink", taper=0.05, swell=0)       # ลำกล้องปืนยาว
    s.line([(318, 250), (330, 248)], 6, color="ochre", taper=0)
    s.place(general("scheme", hat="hunter", robe="jade"), -70, 250, 0.5)

def shot_chess(s):  # #19 ท้าวมหายศเล่นหมากรุกบนชานวิหาร
    full(s, "sky")
    chedi(s, 300, 330, 260)
    box(s, -10, 250, 250, 470, "cobalt", 4)
    for x in (20, 110, 200):
        box(s, x, 260, x + 26, 470, "ochre_d", 3)
    roof(s, 120, 250, 330, 150)
    s.fill([(0, 470), (PW, 470), (PW, PH), (0, PH)], "grey_d", smooth=False)
    s.line([(-5, 470), (365, 470)], 5, taper=0.02)
    s.place(general("neutral"), -60, 330, 0.36)
    box(s, 200, 585, 350, 630, "cream", 4)                                       # กระดานหมากรุก
    for i in range(1, 6):
        s.line([(200 + i*25, 586), (200 + i*25, 629)], 2, taper=0)
    for x in (225, 275, 315):
        s.dot(x, 600, 7, "ink")
    s.shape(ellipse(70, 120, 32, 32, 10), "cream", 4)

def shot_holes(s):  # #23 กระสุนฝังเสารั้ว
    full(s, "sky")
    chedi(s, 230, 520, 470)
    s.fill([(0, 520), (PW, 520), (PW, PH), (0, PH)], "grey", smooth=False)
    s.line([(-5, 520), (365, 520)], 5, taper=0.02)
    for x in (40, 150, 260, 370):                                                # รั้วสำริด
        box(s, x - 14, 300, x + 14, 600, "ochre_d", 4)
        s.shape(ellipse(x, 290, 20, 20, 10), "ochre_d", 4)
    s.line([(-10, 340), (370, 340)], 7, taper=0.02)
    s.line([(-10, 560), (370, 560)], 6, taper=0.02)
    for y in (400, 440):
        s.shape(ellipse(150, y, 9, 8, 8), "ink", 3)
    s.line([(-10, 418), (128, 420)], 4, color="red", taper=0, swell=0, wobble=0.02)
    for i in range(5):
        s.line([(130 - i*18, 405 + i*7), (60 - i*18, 395 + i*12)], 2, color="red", taper=0.6)

SHOTS = [("#11 พรานล่าช้าง", shot_hunter), ("#19 หมากรุกบนชานวิหาร", shot_chess), ("#23 กระสุนฝังเสารั้ว", shot_holes)]

# ---------- ฟิลเตอร์หลัง render ----------
def post(img, kind, seed=3):
    rng = np.random.default_rng(seed)
    a = np.asarray(img, np.float32)
    H, W = a.shape[:2]
    if kind == "plaster":  # ผนังปูน: noise ฟุ้ง + รอยร้าว + ขอบหม่น
        n = rng.normal(0, 1, (H // 4, W // 4))
        n = np.asarray(Image.fromarray(((n + 3) * 40).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255 - 0.5
        a = a * (1 + n[..., None] * 0.18) + rng.normal(0, 5, a.shape)
        out = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        d = ImageDraw.Draw(out)
        for _ in range(7):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            pts = [(x, y)]
            for _ in range(8):
                x += rng.normal(0, 14); y += rng.uniform(4, 20); pts.append((x, y))
            d.line(pts, fill=(110, 88, 64), width=1)
        v = np.asarray(out, np.float32)
        yy, xx = np.mgrid[0:H, 0:W]
        vig = 1 - 0.22 * (((xx - W/2) / (W/2))**2 + ((yy - H/2) / (H/2))**2)
        return Image.fromarray((v * vig[..., None]).clip(0, 255).astype(np.uint8))
    if kind == "woodcut":  # เนื้อไม้: เส้นแนวนอนสั่น + เม็ดหมึกหลุด
        yy = np.arange(H)[:, None]
        grain = (np.sin(yy * 0.9 + np.sin(np.arange(W)[None, :] * 0.03) * 3) > 0.92)
        dark = a.mean(2) < 90
        speck = rng.random((H, W)) < 0.025
        a[(grain & ~dark)] *= 0.86
        a[dark & speck] = (233, 223, 200)
        return Image.fromarray(a.clip(0, 255).astype(np.uint8))
    if kind == "dusk":  # ฟ้าไล่สีส้ม→ม่วง ใต้เงาดำ
        sky = np.zeros_like(a)
        t = np.linspace(0, 1, H)[:, None]
        top, bot = np.array([86, 46, 92]), np.array([240, 150, 64])
        sky[:] = (top + (bot - top) * t)[:, None, :] if False else (top[None, :] + (bot - top)[None, :] * t)[:, None, :]
        is_bg = np.abs(a - np.array([233, 138, 60])).sum(2) < 30
        a[is_bg] = sky[is_bg]
        return Image.fromarray(a.clip(0, 255).astype(np.uint8))
    if kind == "pixel":
        return ST.pixel(img, px=8)
    if kind == "halftone":  # จุดสกรีนในพื้นที่สีเทา
        g = a.mean(2)
        out = np.full_like(a, 243)
        step = 7
        yy, xx = np.mgrid[0:H, 0:W]
        cy, cx = (yy // step) * step + step / 2, (xx // step) * step + step / 2
        gb = np.asarray(Image.fromarray(g.astype(np.uint8)).filter(ImageFilter.BoxBlur(3)), np.float32)
        r = (1 - gb / 255) * step * 0.75
        dots = np.hypot(yy - cy, xx - cx) < r
        out[dots] = (20, 20, 20)
        red = (a[..., 0] - a[..., 1] > 80)
        out[red] = a[red]
        out[g < 40] = (12, 12, 12)
        return Image.fromarray(out.astype(np.uint8))
    return img

def render_style(key, scale=1.25):
    st = STYLES[key]
    PAL.clear(); PAL.update(BASE); PAL.update(st["pal"])
    tiles = []
    for _, fn in SHOTS:
        s0 = Scene(); fn(s0)
        s = Scene(); s.place(s0, 0, 0, scale)
        for i, op in enumerate(s.ops):
            if op[0] == "line":
                s.ops[i] = ("line", op[1], op[2] * max(st["lw"], 0.01), op[3], op[4])
        img = s.render(int(PW * scale), int(PH * scale), bg="paper", ss=2)
        if st["post"]:
            img = post(img, st["post"])
        tiles.append(img)
    PAL.clear(); PAL.update(BASE)
    return tiles

def sheet(keys, out_path, scale=1.0):
    tw, th = int(PW * scale), int(PH * scale)
    gap, lab, head = 24, 90, 100
    W = gap + len(SHOTS) * (tw + gap) + 300
    H = head + len(keys) * (th + gap + 10)
    img = Image.new("RGB", (W, H), (233, 225, 206))
    d = ImageDraw.Draw(img)
    fH, fN, fS = ImageFont.truetype(FONTB, 40), ImageFont.truetype(FONTB, 34), ImageFont.truetype(FONTB.replace("-Bold", ""), 22)
    d.text((gap, 30), "เลือกสไตล์ภาพ · หนานทิพย์ช้าง", font=fH, fill=(31, 26, 28))
    for j, (t, _) in enumerate(SHOTS):
        d.text((300 + gap + j * (tw + gap), 78), t, font=fS, fill=(120, 110, 95))
    for i, k in enumerate(keys):
        y = head + 10 + i * (th + gap + 10)
        st = STYLES[k]
        d.text((gap, y + 10), k, font=ImageFont.truetype(FONTB, 90), fill=(200, 55, 45))
        d.text((gap, y + 120), st["name"], font=fN, fill=(31, 26, 28))
        yy = y + 170
        for part in st["note"].split(" · "):
            d.text((gap, yy), part, font=fS, fill=(110, 100, 86)); yy += 30
        for j, t in enumerate(render_style(k, scale)):
            x = 300 + gap + j * (tw + gap)
            img.paste(t, (x, y))
            d.rectangle([x, y, x + tw - 1, y + th - 1], outline=(31, 26, 28), width=3)
    img.save(out_path)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "styletest"
    os.makedirs(out, exist_ok=True)
    sheet(["A", "B", "C"], f"{out}/styles_1.png", 1.0)
    sheet(["D", "E", "F"], f"{out}/styles_2.png", 1.0)
