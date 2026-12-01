"""Mix voice-over + music + SFX for the Doi Khamo clip, then mux with video.mp4.
Run from the build folder: python3 <repo>/code/khamo_mix.py vo.mp3 music.mp3
Needs durs_vo.json (shot lengths) and vo_segs.json ([start, end] of each spoken line in vo.mp3)."""
import sys, json, subprocess, wave
import numpy as np
from numpy.fft import rfft, irfft

SR = 44100
vo_src, music_src = sys.argv[1], sys.argv[2]
durs = json.load(open("durs_vo.json")); segs = json.load(open("vo_segs.json"))
starts = np.cumsum([0] + durs[:-1]); TOT = float(sum(durs))
N = int(TOT * SR) + SR
PAD0, LEAD = 0.3, 0.06  # VO starts PAD0 s into each shot; keep LEAD s of audio before each line

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)

vo = load(vo_src)
track = np.zeros(N)
for i, (a, b) in enumerate(segs):
    s, e = max(0, int((a - LEAD) * SR)), min(len(vo), int((b + 0.12) * SR))
    clip = vo[s:e].copy()
    f = int(0.02 * SR); clip[:f] *= np.linspace(0, 1, f); clip[-f:] *= np.linspace(1, 0, f)
    t0 = starts[i] + PAD0 + (0.4 if i == 0 else 0) - LEAD
    j = int(t0 * SR); track[j:j + len(clip)] += clip[:max(0, N - j)]

def wav(path, st):
    st = np.clip(st, -1, 1)
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()

wav("vo_track.wav", np.stack([track, track], 1)[:int(TOT * SR)])

# --- SFX ---
rng = np.random.default_rng(3)
L = np.zeros(N); R = np.zeros(N)
def add(sig, t, g=1.0, pan=0.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if j <= i: return
    L[i:j] += sig[:j - i] * g * (1 - pan) ** 0.5; R[i:j] += sig[:j - i] * g * (1 + pan) ** 0.5
def band(x, fc, bw):
    X = rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= np.exp(-((f - fc) / bw) ** 2); return irfft(X, len(x))
def env(n, att, dec): return np.minimum(1, np.arange(n) / (att * SR)) * np.exp(-np.arange(n) / SR * dec)

n = int(2.4 * SR); x = band(rng.normal(0, 1, n), 1800, 1400); add(x / np.abs(x).max() * env(n, 0.04, 1.1), starts[13] + 0.2, 0.4)  # water gush
n = int(0.8 * SR); x = band(rng.normal(0, 1, n), 60, 60); add(x / np.abs(x).max() * env(n, 0.005, 6), starts[12] + durs[12] * 0.55, 0.6)  # thumb thud
for t0 in (starts[14] + 0.2, starts[21] + 0.2):  # temple bells
    for k, fr in enumerate((880, 1318.5, 1760)):
        m = int(3 * SR); tt = np.arange(m) / SR
        add(np.sin(2 * np.pi * fr * tt) * np.exp(-tt * 1.6) * 0.1, t0 + k * 0.18, 1.0, pan=(k - 1) * 0.4)
for i in (9, 10, 17, 20, 26, 28):  # paper tear swish
    n = int(0.45 * SR); x = band(rng.normal(0, 1, n), 1500, 1500) * np.sin(np.linspace(0, np.pi, n)) ** 2
    add(x / np.abs(x).max() * 0.25, starts[i], 1.0)
m = int(5 * SR); tt = np.arange(m) / SR
add(np.sin(2 * np.pi * 98 * tt) * np.exp(-tt * 0.8) * 0.3, starts[-1] + 0.4)  # title gong
wav("sfx.wav", np.stack([L, R], 1)[:int(TOT * SR)])

fade = TOT - 3.0
fc = (f"[1:a]aresample={SR},apad,atrim=0:{TOT:.2f},afade=t=in:d=1.5,afade=t=out:st={fade:.2f}:d=3,volume=0.75[mus];"
      "[0:a]asplit=2[v1][v2];"
      "[mus][v1]sidechaincompress=threshold=0.035:ratio=5:attack=25:release=450:makeup=1[md];"
      "[2:a]volume=0.8[fx];"
      "[md][fx][v2]amix=inputs=3:normalize=0:weights=1 1 1.15,loudnorm=I=-14:TP=-1.5[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "vo_track.wav", "-i", music_src, "-i", "sfx.wav", "-filter_complex", fc,
                "-map", "[out]", "-ar", str(SR), "mix.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "video.mp4", "-i", "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "DoiKhamo_final.mp4"], check=True)
print("done", round(TOT, 2))
