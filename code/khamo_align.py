"""Split vo.mp3 into one segment per narration line (silence detection + DP), writes vo_segs.json.
Line texts are read from khamo_render.SHOTS (subtitle text, numbers read as words via SPOKEN overrides)."""
import re, json, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import khamo_render as K
src = sys.argv[1] if len(sys.argv) > 1 else "vo.mp3"
lines = [s["t"].replace("|", " ").replace("...", "") for s in K.SHOTS if s["t"]]
SPOKEN = {22: "ปีสองพันสี่ร้อยห้าสิบสาม พระราชพิธีบรมราชาภิเษก รัชกาลที่หก", 23: "ปีสองพันสี่ร้อยหกสิบแปด รัชกาลที่เจ็ด",
          24: "ปีสองพันสี่ร้อยเก้าสิบสาม รัชกาลที่เก้า ทรงสรงน้ำมุรธาภิเษก", 25: "ปีสองพันห้าร้อยหกสิบสอง น้ำทิพย์ถูกส่งไปรวมกับน้ำอีกเจ็ดสิบหกจังหวัด",
          26: "ทุกวันนี้ ใครอยากเห็นบ่อนี้ ต้องเดินขึ้นบันไดพันเจ็ดร้อยสี่สิบเก้าขั้น", 27: "ช่วงสุดท้ายชันที่สุด อีกกว่าสี่ร้อยขั้น"}
for k, v in SPOKEN.items(): lines[k] = v
def w(s): return len([c for c in s if c.strip() and not ('ั' <= c <= 'ฺ' or '็' <= c <= '๎')])
W = [w(s) for s in lines]
out = subprocess.run(['ffmpeg', '-i', src, '-af', 'silencedetect=noise=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
dur = float(re.findall(r'Duration: (\d+):(\d+):([\d.]+)', out)[0][2]) + 60 * float(re.findall(r'Duration: (\d+):(\d+):([\d.]+)', out)[0][1])
st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', out)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', out)]
sil = list(zip(st, en + [dur] * (len(st) - len(en))))
s0 = sil[0][1] if sil and sil[0][0] < 0.1 else 0.0
s1 = sil[-1][0] if sil and sil[-1][1] >= dur - 0.05 else dur
cands = [(a, b) for a, b in sil if a > s0 + 0.3 and b < s1 - 0.3]
k = (s1 - s0 - sum(b - a for a, b in cands) * 0.7) / sum(W)
pts = [(s0, s0)] + cands + [(s1, s1)]
N, P, INF = len(W), len(pts), 1e18
dp = [[INF] * P for _ in range(N + 1)]; bk = [[None] * P for _ in range(N + 1)]; dp[0][0] = 0
for i in range(1, N + 1):
    for j in range(1, P):
        if (i == N) != (j == P - 1): continue
        for p in range(j):
            if dp[i - 1][p] >= INF: continue
            d = pts[j][0] - pts[p][1]; e = k * W[i - 1]
            c = ((d - e) / (0.35 * e + 0.5)) ** 2
            if 0 < j < P - 1: c -= 2.0 * min(pts[j][1] - pts[j][0], 1.0)
            c += 2.0 * sum(min(pts[q][1] - pts[q][0], 1.0) for q in range(p + 1, j) if pts[q][1] - pts[q][0] > 0.3)
            if dp[i - 1][p] + c < dp[i][j]: dp[i][j] = dp[i - 1][p] + c; bk[i][j] = p
j = P - 1; segs = []
for i in range(N, 0, -1):
    p = bk[i][j]; segs.append((pts[p][1], pts[j][0])); j = p
segs = segs[::-1]
for i, (a, b) in enumerate(segs): print(i, f"{a:6.2f}-{b:6.2f} {b - a:5.2f} exp {k * W[i]:5.2f}", lines[i])
json.dump(segs, open("vo_segs.json", "w"))
