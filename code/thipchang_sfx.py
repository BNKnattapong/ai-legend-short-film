"""เสียงประกอบสังเคราะห์ (0 เครดิต) ตอนหนานทิพย์ช้าง → sfx.wav
รันในโฟลเดอร์ build (ต้องมี durs_vo.json): python3 <repo>/code/thipchang_sfx.py
เวลาอ้างอิงจากจุดเริ่มช็อต: ฉีกกระดาษตอนทรานซิชัน tear, ปืน (#2, #22, #24), น้ำในท่อ (#17), ฆ้อง (#1, #32)
"""
import json, itertools, os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from thipchang_render import SHOTS

SR = 44100
D = json.load(open("durs_vo.json"))
T0 = [0] + list(itertools.accumulate(D))
N = int((T0[-1] + 1) * SR)
L, R = np.zeros(N), np.zeros(N)
rng = np.random.default_rng(7)

def add(sig, t, g=1.0, pan=0.0):
    i = int(t * SR); n = min(len(sig), N - i)
    if n <= 0: return
    L[i:i+n] += sig[:n] * g * (1 - max(pan, 0)); R[i:i+n] += sig[:n] * g * (1 + min(pan, 0))

def env(n, att, dec):
    k = np.arange(n) / SR
    return np.minimum(1, k / max(att, 1e-4)) * np.exp(-k * dec)

def lowpass(x, a):
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y

def gunshot(dist=1.0):
    n = int(1.6 * SR)
    crack = rng.normal(0, 1, n) * env(n, 0.001, 38 * dist)
    boom = np.sin(2 * np.pi * 55 * np.arange(n) / SR) * env(n, 0.002, 6)
    tail = lowpass(rng.normal(0, 1, n), 0.05) * env(n, 0.01, 2.5) * 3
    s = crack * 0.9 + boom * 0.8 + tail * 0.5
    return s / (np.abs(s).max() + 1e-9) / dist

def gong(f=110, dur=5.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * m * t + 2 * np.sin(2 * np.pi * 0.7 * t)) for m, a in ((1, 1), (2.76, 0.5), (5.4, 0.25), (8.9, 0.1)))
    return s * env(n, 0.005, 0.8) * 0.5

def tear():
    n = int(0.55 * SR)
    s = rng.normal(0, 1, n) * (0.4 + 0.6 * (rng.random(n) > 0.92))
    return np.diff(np.concatenate([[0], s])) * env(n, 0.02, 4) * 0.35

def drip():
    n = int(0.4 * SR); t = np.arange(n) / SR
    f = 900 + 1500 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 18) * 0.4

def ping():
    n = int(2.5 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1760 * t) + 0.4 * np.sin(2 * np.pi * 2640 * t)) * env(n, 0.001, 2.2) * 0.25

add(gong(98), 0.0, 0.5)
add(ping(), 0.4, 0.6)
add(gunshot(), T0[1] + 0.05, 0.6)                   # #2 กระสุน
for i, sh in enumerate(SHOTS):
    if sh.get("tr") == "tear" and i > 0:
        add(tear(), T0[i], 0.8, pan=0.3)
for k in range(6):                                  # #17 น้ำในท่อ
    add(drip(), T0[16] + 0.3 + k * 0.55 + rng.uniform(0, 0.2), 0.5, pan=rng.uniform(-0.5, 0.5))
add(gunshot(), T0[21] + 0.02, 1.0)                  # #22 ปัง!
for k in range(9):                                  # #24 ยิงกระหน่ำ (ไกล)
    add(gunshot(dist=2.2), T0[23] + 0.2 + k * 0.38 + rng.uniform(0, 0.15), 0.7, pan=rng.uniform(-0.7, 0.7))
add(gong(82, 6.0), T0[31] + 0.2, 0.7)                # ชื่อเรื่อง

mx = max(np.abs(L).max(), np.abs(R).max(), 1e-9)
st = (np.stack([L, R], 1) / mx * 0.8 * 32767).astype(np.int16)
with wave.open("sfx.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print("sfx.wav", round(N / SR, 1))
