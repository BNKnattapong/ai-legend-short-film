"""ink.py — วาดการ์ตูนลายหมึกด้วยโค้ดล้วน (ไม่มีภาพ AI)
จุด → เส้นโค้ง Catmull-Rom → เส้นหมึกหนาบาง (แรงกด / ปลายเรียว / มือสั่น)
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ---------- พาเลตล็อก 5 สี (+เงา +หมึก) ----------
PAL = {
    "cobalt": "#2E4C8F", "cobalt_d": "#22386B",
    "salmon": "#E8775C", "salmon_d": "#C95E47",
    "cream":  "#F2E4C4", "cream_d":  "#DCC9A0",
    "ochre":  "#DDA23C", "ochre_d":  "#B9822A",
    "jade":   "#3F7E60", "jade_d":   "#2E6049",
    "ink":    "#1F1A1C", "paper":    "#F4EAD2",
}

def hex2rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def mix(c1, c2, a):
    a1, a2 = hex2rgb(c1), hex2rgb(c2)
    return tuple(int(x + (y - x) * a) for x, y in zip(a1, a2))

# ---------- เรขาคณิต ----------
def catmull(pts, n=10, closed=False):
    P = np.asarray(pts, float)
    P = np.vstack([P[-1], P, P[0], P[1]]) if closed else np.vstack([P[0], P, P[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i-1], P[i], P[i+1], P[i+2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t*t, t*t*t
            out.append(0.5*((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t2 + (-p0+3*p1-3*p2+p3)*t3))
    out.append(P[-2] if not closed else out[0])
    return np.array(out)

def ink_poly(pts, w, taper=0.25, wobble=0.12, swell=0.4, seed=0, upto=1.0, closed=False):
    """จุด → โพลิกอนเส้นหมึกหนาบาง"""
    sp = catmull(pts, closed=closed)
    seg = np.hypot(*np.diff(sp, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    if cum[-1] == 0: return None
    s = cum / cum[-1]
    keep = s <= upto + 1e-9
    if keep.sum() < 2: return None
    tan = np.gradient(sp, axis=0)
    tan /= np.maximum(np.hypot(*tan.T), 1e-9)[:, None]
    nrm = np.stack([-tan[:, 1], tan[:, 0]], 1)
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6.28, 3)
    press = (1 - swell) + swell * np.sin(np.pi * s)                       # แรงกด
    taper_f = np.clip(np.minimum(s, 1 - s) / taper, 0, 1) ** 0.7 if taper > 0 else 1  # ปลายเรียว
    wob = 1 + wobble * (np.sin(s*17+ph[0]) + 0.5*np.sin(s*41+ph[1])) / 1.5      # มือสั่น
    hw = np.maximum(0.5 * w * press * taper_f * wob, 0.35)
    jit = (wobble * w * 0.25) * np.sin(s*9+ph[2])[:, None] * nrm             # เส้นแกว่งเล็กน้อย
    c = sp + jit
    L, R = (c + nrm*hw[:, None])[keep], (c - nrm*hw[:, None])[keep]
    return np.vstack([L, R[::-1]])

def ellipse(cx, cy, rx, ry, n=12, rot=0, squash=None):
    pts = []
    for i in range(n):
        a = 2*math.pi*i/n + rot
        x, y = rx*math.cos(a), ry*math.sin(a)
        if squash and y > 0: x *= squash
        pts.append((cx + x, cy + y))
    return pts

# ---------- ตัวเรนเดอร์ ----------
class Scene:
    """เก็บคำสั่งวาดเป็นลำดับ เพื่อเรนเดอร์ภาพนิ่ง หรือทำแอนิเมชันเส้นวาดเอง"""
    def __init__(self): self.ops = []
    def fill(self, pts, color, smooth=True):
        self.ops.append(("fill", pts, color, smooth))
    def dot(self, x, y, r, color):
        self.ops.append(("dot", (x, y), r, color))
    def line(self, pts, w=6, color="ink", **kw):
        self.ops.append(("line", pts, w, color, kw))
    def shape(self, pts, color, w=6, smooth=True, shade=None):
        """พื้นสี (+เงา) + เส้นขอบหมึก"""
        self.fill(pts, color, smooth)
        if shade: self.fill(shade[0], shade[1], smooth)
        if smooth:
            self.line(pts, w, closed=True, taper=0.04, swell=0.3)
        else:  # มุมคม: ลากทีละด้าน เหมือนตวัดพู่กันทีละเส้น
            n = len(pts)
            for i in range(n):
                a, b = np.array(pts[i], float), np.array(pts[(i+1) % n], float)
                v = (b - a) * 0.03
                self.line([tuple(a - v), tuple((a+b)/2), tuple(b + v)], w, taper=0.18, swell=0.45)
    def text(self, xy, s, size, color, anchor="mm"):
        self.ops.append(("text", xy, s, size, color, anchor))

    def place(self, other, dx, dy, k=1.0):
        T = lambda pts: [(dx + x*k, dy + y*k) for x, y in pts]
        for op in other.ops:
            if op[0] == "fill": self.ops.append(("fill", T(op[1]), op[2], op[3]))
            elif op[0] == "dot": self.ops.append(("dot", T([op[1]])[0], op[2]*k, op[3]))
            elif op[0] == "line": self.ops.append(("line", T(op[1]), op[2]*k, op[3], op[4]))
            else: self.ops.append(op)

    def render(self, W, H, bg="paper", ss=3, line_t=1.0, color_a=1.0, font=None):
        img = Image.new("RGB", (W*ss, H*ss), hex2rgb(PAL[bg]))
        d = ImageDraw.Draw(img)
        nlines = sum(op[0] == "line" for op in self.ops)
        li = 0
        for op in self.ops:
            kind = op[0]
            if kind in ("fill", "dot"):
                col = mix(PAL[bg], PAL[op[2] if kind == "fill" else op[3]], color_a)
                if kind == "fill":
                    P = catmull(op[1], closed=True) if op[3] else np.asarray(op[1], float)
                    d.polygon([tuple(p*ss) for p in P], fill=col)
                else:
                    (x, y), r = op[1], op[2]
                    d.ellipse([(x-r)*ss, (y-r)*ss, (x+r)*ss, (y+r)*ss], fill=col)
            elif kind == "line":
                # แต่ละเส้นเริ่มตามลำดับ → ได้เอฟเฟกต์ "เส้นวาดตัวเอง"
                start = 0.85 * li / max(nlines, 1)
                prog = 1.0 if line_t >= 1 else np.clip((line_t - start) / 0.15, 0, 1)
                li += 1
                if prog <= 0: continue
                _, pts, w, color, kw = op
                poly = ink_poly(pts, w, seed=li, upto=prog, **kw)
                if poly is not None:
                    d.polygon([tuple(p*ss) for p in poly], fill=hex2rgb(PAL[color]))
            elif kind == "text" and font and color_a > 0:
                _, (x, y), s, size, color, anchor = op
                f = ImageFont.truetype(font, size*ss)
                d.text((x*ss, y*ss), s, font=f, fill=mix(PAL[bg], PAL[color], color_a), anchor=anchor)
        return img.resize((W, H), Image.LANCZOS)
