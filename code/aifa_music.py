"""Guide score + SFX for the Ai Fa episode (synthesized, 0 credits) — use until a Lyria / ElevenLabs track replaces it.
Run from the build folder (needs durs_vo.json): python3 <repo>/code/aifa_music.py  -> music.wav, sfx.wav"""
import json, wave
import numpy as np
from numpy.fft import rfft, irfft

SR = 44100
durs = json.load(open("durs_vo.json"))
starts = np.cumsum([0] + durs[:-1]); TOT = float(sum(durs)); N = int(TOT * SR) + SR
rng = np.random.default_rng(11)
tt = np.arange(N) / SR

def mk(): return np.zeros(N), np.zeros(N)
mL, mR = mk(); fL, fR = mk()
def add(sig, t, g=1.0, pan=0.0, fx=False):
    L, R = (fL, fR) if fx else (mL, mR)
    i = int(t * SR); j = min(N, i + len(sig))
    if j <= i or i < 0: return
    L[i:j] += sig[:j - i] * g * (1 - pan) ** 0.5; R[i:j] += sig[:j - i] * g * (1 + pan) ** 0.5
def lowpass(x, fc):
    X = rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[f > fc] *= np.exp(-(f[f > fc] - fc) / 200); return irfft(X, len(x))
def band(x, fc, bw):
    X = rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= np.exp(-((f - fc) / bw) ** 2); return irfft(X, len(x))
def env(n, att, dec): return np.minimum(1, np.arange(n) / (att * SR)) * np.exp(-np.arange(n) / SR * dec)

_ks = {}
def ks(freq):
    if freq not in _ks:
        n = int(2.6 * SR); p = int(round(SR / freq)); out = np.zeros(n); out[:p] = rng.uniform(-1, 1, p)
        for k in range(p, n): out[k] = 0.4985 * (out[k - p] + out[k - p + 1])
        out *= np.exp(-np.arange(n) / SR * 0.9); _ks[freq] = out / (np.abs(out).max() + 1e-9)
    return _ks[freq]

S = lambda i: float(starts[i])
# sections: (start, end, mood)
SEC = [(0, S(5), "dark"), (S(5), S(13), "warm"), (S(13), S(21), "tense"), (S(21), S(26), "battle"),
       (S(26), S(28), "somber"), (S(28), S(30), "warm"), (S(30), TOT, "soft")]
def mood(t):
    for a, b, m in SEC:
        if a <= t < b: return m
    return "soft"

scale = [0, 3, 5, 7, 10, 12, 15, 17, 19]  # minor pentatonic on D
def note(i, base=146.83): return base * 2 ** (scale[i] / 12)
phr = [[4, 3, 2, None, 1, 2, None, None], [2, 3, 4, 6, 4, None, 3, None], [3, 2, 1, None, 0, 1, 2, None], [1, None, 2, 3, 2, 1, 0, None]]
beat = 60 / 72; t = 1.2; k = 0
while t < TOT - 5:
    for n in phr[k % 4]:
        m = mood(t)
        if n is not None and m != "battle":
            g = {"dark": 0.1, "warm": 0.22, "tense": 0.14, "somber": 0.1, "soft": 0.16}[m]
            add(ks(note(n + (0 if m != "warm" else 1))), t, g, pan=0.25)
        t += beat
    k += 1

# drone with mood-dependent level
d = 0.06 * (np.sin(2 * np.pi * 73.4 * tt) + 0.6 * np.sin(2 * np.pi * 110 * tt) + 0.2 * np.sin(2 * np.pi * 146.8 * tt))
lvl = np.array([{"dark": 1.3, "warm": 0.8, "tense": 1.2, "battle": 1.5, "somber": 1.1, "soft": 0.9}[mood(x)] for x in tt[::SR // 10]])
lvl = np.repeat(lvl, SR // 10)[:N]; lvl = np.convolve(lvl, np.ones(SR) / SR, "same")
d *= lvl * (0.8 + 0.2 * np.sin(2 * np.pi * 0.1 * tt)) * np.clip(tt / 3, 0, 1) * np.clip((TOT - tt) / 3, 0, 1)
mL += d; mR += d
wind = lowpass(rng.normal(0, 1, N), 500) * 0.02; mL += wind; mR += np.roll(wind, 3000)

def drum(t, g=0.5):
    n = int(0.9 * SR); x = np.sin(2 * np.pi * 55 * np.arange(n) / SR * (1 + 0.6 * np.exp(-np.arange(n) / SR * 18))) * env(n, 0.003, 5)
    add(x, t, g)
# tense heartbeat drum (shots 13-20), battle drums (21-25)
t = S(13)
while t < S(21): drum(t, 0.25); drum(t + 0.32, 0.15); t += 60 / 60
t = S(21)
while t < S(26): drum(t, 0.55); drum(t + 0.21, 0.3); t += 60 / 96
for a, b in ((S(26), S(28)),):  # somber gong
    m = int(5 * SR); g = np.sin(2 * np.pi * 98 * tt[:m]) * np.exp(-tt[:m] * 0.7) * 0.3; add(g, a + 0.2, 1.0)

# --- SFX ---
def swish(t):
    n = int(0.45 * SR); x = band(rng.normal(0, 1, n), 1500, 1500) * np.sin(np.linspace(0, np.pi, n)) ** 2
    add(x / np.abs(x).max() * 0.25, t, 1.0, fx=True)
for i in (5, 11, 12, 20, 28, 30): swish(S(i))
def rumble(t, g=0.7):
    n = int(2.5 * SR); x = lowpass(rng.normal(0, 1, n), 120); add(x / np.abs(x).max() * env(n, 0.05, 1.4), t, g, fx=True)
rumble(S(0) + 0.1, 0.5); rumble(S(21) + 0.1); rumble(S(24) + 0.2, 0.9)
n = int(durs[25] * SR); cr = band(rng.normal(0, 1, n), 2500, 2000) * (rng.random(n) < 0.004) * 6
add(lowpass(cr, 4000) + lowpass(rng.normal(0, 1, n), 300) * 0.15, S(25), 0.35, fx=True)  # fire
n = int(durs[15] * SR); rn = band(rng.normal(0, 1, n), 3500, 2500); add(rn / np.abs(rn).max() * np.minimum(1, np.arange(n) / SR), S(15), 0.12, fx=True)  # rain
n = int(durs[30] * SR); wt = band(rng.normal(0, 1, n), 900, 700) * (0.7 + 0.3 * np.sin(np.arange(n) / SR * 5)); add(wt / np.abs(wt).max(), S(30), 0.1, fx=True)  # stream
m = int(6 * SR); add(np.sin(2 * np.pi * 73.4 * tt[:m]) * np.exp(-tt[:m] * 0.6) * 0.45, starts[-1] + 0.3, 1.0, fx=True)  # title gong

def wav(path, L, R, norm=None):
    st = np.stack([L, R], 1)[:int(TOT * SR)]
    if norm: st = st / (np.abs(st).max() + 1e-9) * norm
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
wav("music.wav", mL, mR, 0.85); wav("sfx.wav", fL, fR)
print("ok", round(TOT, 2))
