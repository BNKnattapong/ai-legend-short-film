"""Restyle finished mural scenes (1296x2304) into other looks: neon, comic, pixel, chalk, minimal.
Each style is a function scene(RGB) -> RGB of the same size, so render.py can apply it per frame."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageChops

def _lines(img, thr=26, grow=1):
    """Outline mask (0..255): the mural's thin dark ink strokes + colour-area edges."""
    L = img.convert("L")
    g = np.asarray(L, np.float32)
    local = np.asarray(L.filter(ImageFilter.GaussianBlur(7)), np.float32)
    ink = np.clip((local - g - 10) * 9, 0, 255)  # darker than its surroundings = ink line
    b = np.asarray(L.filter(ImageFilter.GaussianBlur(1.2)), np.float32)
    gx = np.abs(np.roll(b, -2, 1) - np.roll(b, 2, 1)); gy = np.abs(np.roll(b, -2, 0) - np.roll(b, 2, 0))
    edge = np.clip((np.hypot(gx, gy) - thr * 2.2) * 6, 0, 255)
    m = Image.fromarray(np.maximum(ink, edge).astype(np.uint8))
    if grow: m = m.filter(ImageFilter.MaxFilter(2 * grow + 1))
    return m

def neon(img):
    m = _lines(img, 22, 1)
    a = np.asarray(img, np.float32)
    # pink for warm parts of the picture, cyan for cool/neutral
    warm = (a[..., 0] - a[..., 2]) > 45
    cyan = np.array([80, 230, 255], np.float32); pink = np.array([255, 70, 200], np.float32)
    col = np.where(warm[..., None], pink, cyan)
    mk = np.asarray(m, np.float32)[..., None] / 255
    line = Image.fromarray(np.clip(col * mk, 0, 255).astype(np.uint8))
    base = np.zeros_like(a); base[:] = (10, 8, 24)
    yy = np.linspace(0, 1, a.shape[0])[:, None, None]
    base = base + np.array([30, 10, 50]) * yy  # faint purple floor glow
    out = Image.fromarray(base.astype(np.uint8))
    for r, k in ((26, 0.9), (9, 1.0)):
        out = ImageChops.add(out, ImageChops.multiply(line.filter(ImageFilter.GaussianBlur(r)), Image.new("RGB", img.size, tuple(int(255 * k) for _ in range(3)))))
    out = ImageChops.add(out, line)
    core = Image.fromarray((np.asarray(m, np.float32) * 0.55).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))
    return ImageChops.add(out, Image.merge("RGB", (core, core, core)))

def minimal(img):
    m = _lines(img, 30, 0)
    m = m.point(lambda v: 255 if v > 110 else 0).filter(ImageFilter.MedianFilter(3))
    out = Image.new("RGB", img.size, (250, 248, 242))
    out.paste((24, 24, 24), mask=m.filter(ImageFilter.GaussianBlur(0.8)))
    return out

def chalk(img, seed=1):
    m = _lines(img, 24, 2).point(lambda v: min(255, v * 2)).filter(ImageFilter.GaussianBlur(1.0))
    rng = np.random.default_rng(seed)
    h, w = img.size[1], img.size[0]
    grain = rng.random((h, w)) ** 0.6
    mk = np.asarray(m, np.float32) / 255 * (0.55 + 0.45 * grain)
    board = np.zeros((h, w, 3), np.float32); board[:] = (38, 58, 48)
    smudge = np.asarray(Image.fromarray((rng.random((h // 16, w // 16)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    board += (smudge[..., None] - 0.5) * 18
    a = np.asarray(img, np.float32)
    # pale chalk tint from the original colour (yellowish for gold, pinkish for red, white otherwise)
    tint = 0.75 * np.array([240, 238, 228]) + 0.25 * a
    flat = np.asarray(img.convert("L"), np.float32) / 255
    fill = (1 - flat) ** 2 * 0.16 * grain  # faint chalk shading in dark areas
    out = board * (1 - mk[..., None]) + tint * mk[..., None] + 230 * fill[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

PIX_PAL = [(26, 18, 44), (60, 30, 80), (110, 52, 120), (176, 80, 150), (240, 130, 170), (255, 200, 180),
           (250, 236, 200), (60, 90, 70), (90, 140, 80), (150, 190, 90), (70, 110, 170), (120, 190, 220),
           (200, 150, 70), (240, 200, 80), (150, 60, 40), (120, 100, 80)]
def pixel(img, px=8):
    w, h = img.size; sw, sh = w // px, h // px
    small = img.resize((sw, sh), Image.BOX)
    q = small.quantize(colors=18, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    qa = np.asarray(q, np.float32)
    # 8-bit sunset grade: shadows to deep purple, highlights to pink-peach
    l = qa.mean(-1, keepdims=True) / 255
    grade = (1 - l) * np.array([48, 22, 92]) + l * np.array([255, 176, 190])
    sat = 1.35; g = qa.mean(-1, keepdims=True); qa = np.clip(g + (qa - g) * sat, 0, 255)
    q = Image.fromarray(np.clip(qa * 0.6 + grade * 0.4, 0, 255).astype(np.uint8))
    q = q.quantize(colors=16, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    ink = _lines(img, 26, 0).resize((sw, sh), Image.BOX).point(lambda v: 255 if v > 60 else 0)
    q.paste((26, 18, 44), mask=ink)
    return q.resize((w, h), Image.NEAREST)
def lerp_arr(a, b, t): return a + (b - a) * t

def comic(img, burst_center=None, sfx=None, font=None):
    w, h = img.size
    a = np.asarray(img.filter(ImageFilter.SMOOTH_MORE), np.float32)
    # flat posterised colours, boosted saturation
    g = a.mean(-1, keepdims=True); a = np.clip(g + (a - g) * 1.5, 0, 255)
    a = (np.round(a / 64) * 64).clip(0, 255)
    out = Image.fromarray(a.astype(np.uint8))
    if burst_center:  # radial speed burst behind everything light
        cx, cy = burst_center
        lay = Image.new("RGB", (w, h), (255, 226, 80)); d = ImageDraw.Draw(lay)
        for k in range(36):
            a0 = 2 * math.pi * k / 36
            d.polygon([(cx, cy), (cx + 3000 * math.cos(a0), cy + 3000 * math.sin(a0)), (cx + 3000 * math.cos(a0 + 0.08), cy + 3000 * math.sin(a0 + 0.08))], fill=(255, 150, 40))
        lum = np.asarray(img.convert("L"), np.float32)
        mk = Image.fromarray(((lum > 150) & (np.arange(h)[:, None] < cy + 200)).astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(2))
        out.paste(lay, mask=mk)
    # halftone dots in the shadows
    lum = np.asarray(img.convert("L"), np.float32)
    dots = Image.new("L", (w, h), 0); dd = ImageDraw.Draw(dots)
    step = 18
    for y in range(0, h, step):
        for x in range((y // step) % 2 * step // 2, w, step):
            v = 1 - lum[min(h - 1, y), min(w - 1, x)] / 255
            r = step * 0.55 * max(0, v - 0.45) / 0.55
            if r > 1: dd.ellipse([x - r, y - r, x + r, y + r], fill=90)
    out.paste((20, 20, 40), mask=dots)
    ink = _lines(img, 24, 2).point(lambda v: 255 if v > 90 else 0)
    out.paste((14, 12, 20), mask=ink)
    if sfx and font:
        d = ImageDraw.Draw(out); x, y = sfx[1]
        d.text((x, y), sfx[0], font=font, fill=(255, 240, 60), stroke_width=16, stroke_fill=(14, 12, 20), anchor="mm")
    return out

STYLES = {"neon": neon, "comic": comic, "pixel": pixel, "chalk": chalk, "minimal": minimal}

_PAL = {}
def pixel_video(img, key, px=8):
    """Pixel Art for video: fixed 8 px grid on the output frame and one palette per shot (no flicker)."""
    w, h = img.size; sw, sh = w // px, h // px
    small = img.resize((sw, sh), Image.BOX)
    qa = np.asarray(small, np.float32)
    l = qa.mean(-1, keepdims=True) / 255
    grade = (1 - l) * np.array([48, 22, 92]) + l * np.array([255, 176, 190])
    g = qa.mean(-1, keepdims=True); qa = np.clip(g + (qa - g) * 1.6, 0, 255)
    graded = Image.fromarray(np.clip(qa * 0.7 + grade * 0.3, 0, 255).astype(np.uint8))
    if key not in _PAL:
        _PAL[key] = graded.quantize(colors=16, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = graded.quantize(palette=_PAL[key], dither=Image.Dither.NONE).convert("RGB")
    half = img.resize((w // 2, h // 2), Image.BILINEAR)
    ink = _lines(half, 26, 0).resize((sw, sh), Image.BOX).point(lambda v: 255 if v > 60 else 0)
    q.paste((26, 18, 44), mask=ink)
    return q.resize((w, h), Image.NEAREST)
