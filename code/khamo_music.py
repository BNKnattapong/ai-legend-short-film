import json, numpy as np, wave
SR = 44100
durs = json.load(open("durs.json"))  # khamo: written by khamo_render.py times
starts = np.cumsum([0] + durs[:-1]); TOT = sum(durs)
N = int(TOT * SR) + SR
rng = np.random.default_rng(1)
mixL = np.zeros(N); mixR = np.zeros(N)

def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if j <= i: return
    mixL[i:j] += sig[:j - i] * gain * (1 - pan) ** 0.5
    mixR[i:j] += sig[:j - i] * gain * (1 + pan) ** 0.5

def pluck(freq, length=2.4, bright=0.5):
    n = int(length * SR); p = int(SR / freq)
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for k in range(n):
        out[k] = buf[k % p]
        buf[k % p] = 0.996 * (bright * buf[k % p] + (1 - bright) * buf[(k + 1) % p]) if True else 0
    return out * np.exp(-np.arange(n) / SR * 1.3)

# Karplus-Strong vectorized-ish cache
_cache = {}
def ks(freq):
    if freq not in _cache:
        n = int(2.6 * SR); p = int(round(SR / freq))
        out = np.zeros(n); out[:p] = rng.uniform(-1, 1, p)
        for k in range(p, n):
            out[k] = 0.4985 * (out[k - p] + out[k - p + 1 if k - p + 1 < k else k - p])
        out *= np.exp(-np.arange(n) / SR * 0.9)
        _cache[freq] = out / (np.abs(out).max() + 1e-9)
    return _cache[freq]

base = 220.0  # A3 pentatonic: A C D E G
scale = [0, 3, 5, 7, 10, 12, 15, 17, 19, 22, 24]
def note(i): return base * 2 ** (scale[i] / 12)

# melody phrases (index into scale), slow & sparse like a sueng
phr = [[5, 4, 3, None, 2, 3, None, None], [3, 4, 5, 7, 5, None, 4, None], [4, 3, 2, None, 0, 2, 3, None], [2, None, 3, 4, 3, 2, 0, None]]
beat = 60 / 76
t = 0.0; k = 0
quiet = [(starts[11], starts[14])]  # thumb press / spring: thinner music
while t < TOT - 5:
    for n in phr[k % len(phr)]:
        if n is not None:
            q = any(a <= t < b for a, b in quiet)
            add(ks(note(n)), t, 0.22 if not q else 0.08, pan=0.25)
            if k % 2 == 1 and rng.random() < 0.4:
                add(ks(note(max(0, n - 2))), t + beat / 2, 0.1, pan=-0.3)
        t += beat
    k += 1

# drone (A2 + E3) with slow tremolo
tt = np.arange(N) / SR
drone = 0.06 * (np.sin(2 * np.pi * 110 * tt) + 0.6 * np.sin(2 * np.pi * 164.8 * tt) + 0.25 * np.sin(2 * np.pi * 220 * tt))
drone *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.12 * tt)
fade = np.clip(tt / 4, 0, 1) * np.clip((TOT - tt) / 3, 0, 1)
mixL += drone * fade; mixR += drone * fade

# soft wind
noise = rng.normal(0, 1, N)
from numpy.fft import rfft, irfft
def lowpass(x, fc):
    X = rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[f > fc] *= np.exp(-(f[f > fc] - fc) / 200); return irfft(X, len(x))
wind = lowpass(noise, 500) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * tt + 1)) * 0.025
mixL += wind; mixR += np.roll(wind, 4000)

def rumble(t, length=2.5, g=0.8):
    n = int(length * SR); x = lowpass(rng.normal(0, 1, n), 120)
    env = np.minimum(1, np.arange(n) / (0.05 * SR)) * np.exp(-np.arange(n) / SR * 1.4)
    x = x / np.abs(x).max() * env
    add(x, t, g);
    # rock clacks
    for i in range(10):
        m = int(0.05 * SR); c = rng.normal(0, 1, m) * np.exp(-np.arange(m) / SR * 80)
        add(c, t + rng.uniform(0.1, 1.4), 0.25, pan=rng.uniform(-0.6, 0.6))

# water burst at the spring (shot 13)
n = int(2.2 * SR); x = rng.normal(0, 1, n)
X = rfft(x); f = np.fft.rfftfreq(n, 1 / SR); X *= np.exp(-((f - 1800) / 1400) ** 2); x = irfft(X, n)
x = x / np.abs(x).max() * np.minimum(1, np.arange(n) / (0.04 * SR)) * np.exp(-np.arange(n) / SR * 1.2)
add(x, starts[13] + 0.15, 0.45)
# soft low thud when the thumb presses (shot 12)
add(lowpass(rng.normal(0, 1, int(0.8 * SR)), 90) * np.exp(-np.arange(int(0.8 * SR)) / SR * 5) * 3, starts[12] + durs[12] * 0.55, 0.5)
# temple chimes at the prophecy (14) and the title
for t0 in (starts[14] + 0.2, starts[21] + 0.2):
    for k, fr in enumerate((880, 1318.5, 1760)):
        m = int(3 * SR); tt2 = np.arange(m) / SR
        add(np.sin(2 * np.pi * fr * tt2) * np.exp(-tt2 * 1.6) * 0.12, t0 + k * 0.18, 1.0, pan=(k - 1) * 0.4)
for i in (9, 10, 17, 20, 26, 28):  # paper tear swish
    n = int(0.45 * SR); x = rng.normal(0, 1, n) * np.sin(np.linspace(0, np.pi, n)) ** 2
    add(lowpass(x, 3000) * 0.5, starts[i], 0.35)
# low gong at title
g = np.sin(2 * np.pi * 98 * tt[:int(5 * SR)]) * np.exp(-tt[:int(5 * SR)] * 0.8) * 0.35
add(g, starts[-1] + 0.4, 1.0)

st = np.stack([mixL, mixR], 1)[:int(TOT * SR)]
st /= np.abs(st).max() / 0.85
w = wave.open("music.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
print("ok", TOT)
