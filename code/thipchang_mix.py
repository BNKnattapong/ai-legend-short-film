"""Mix for the Thip Chang episode (copy of aifa_mix.py), then mux with video.mp4.
Run from the build folder:  python3 <repo>/code/aifa_mix.py [vo.mp3|-] [music file]
- vo.mp3: the continuous ElevenLabs narration; it is laid in whole, starting at 0.3 s (shot lengths in durs_vo.json were
  cut from its line timings, so no per-line splitting is needed). Pass "-" for a music-only guide cut.
- music defaults to music.wav from thipchang_sfx.py; sfx.wav is added if present. Output: ThipChang_final.mp4 (or ThipChang_guide_noVO.mp4)."""
import sys, json, os, subprocess
SR = 44100
vo = sys.argv[1] if len(sys.argv) > 1 else "-"
music = sys.argv[2] if len(sys.argv) > 2 else "music.wav"
TOT = float(sum(json.load(open("durs_vo.json"))))
fade = TOT - 3.0
ins = []; fc = []
ins += ["-i", music]; fc.append(f"[0:a]aresample={SR},apad,atrim=0:{TOT:.2f},afade=t=in:d=1.5,afade=t=out:st={fade:.2f}:d=3,volume=0.8[mus]")
idx = 1; mixin = []
if os.path.exists("sfx.wav"):
    ins += ["-i", "sfx.wav"]; fc.append(f"[{idx}:a]volume=0.9[fx]"); idx += 1; mixin.append("[fx]")
if vo != "-":
    ins += ["-i", vo]
    fc.append(f"[{idx}:a]aresample={SR},adelay=300|300,apad,atrim=0:{TOT:.2f},asplit=2[v1][v2]")
    fc.append("[mus][v1]sidechaincompress=threshold=0.035:ratio=5:attack=25:release=450:makeup=1[md]")
    mixin = ["[md]"] + mixin + ["[v2]"]; w = " ".join(["1"] * (len(mixin) - 1) + ["1.15"])
else:
    mixin = ["[mus]"] + mixin; w = " ".join(["1"] * len(mixin))
fc.append("".join(mixin) + f"amix=inputs={len(mixin)}:normalize=0:weights={w},loudnorm=I=-14:TP=-1.5[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", str(SR), "mix.wav"], check=True)
out = "ThipChang_final.mp4" if vo != "-" else "ThipChang_guide_noVO.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "video.mp4", "-i", "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
print("done", out, round(TOT, 2))
