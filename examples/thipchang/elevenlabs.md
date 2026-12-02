# ElevenLabs — เสียงพากย์และเพลง ตอนหนานทิพย์ช้าง (2 ธ.ค. 2569)

- Flow: A8fDLa4aqx6hyyhQAHqB
- เสียงพากย์: `eleven_v4` · Duang (`jucSqawHKM1rUNf78oZQ`) · 1 เทค · 1,847 เครดิต · 114.4 วิ · บทพร้อมแท็กใน `vo_prompt.txt`
- timing: Scribe ต่อจาก node เสียง → **เก็บ 165 เครดิต** (ตอนก่อนบันทึกว่า 0) → `vo_segs.json` (31 บรรทัด) → `durs_vo.json` (32 ช็อต รวม 119.94 วิ) เทียบ silencedetect แล้วตรง ±0.3 วิ
- เพลง: `eleven_music_v2_5` 1 เวอร์ชัน · ประเมิน 1,650 เก็บจริง 900 เครดิต · ได้ยาว 151 วิ (ขอ 2:04) ตัด + fade ใน `thipchang_mix.py` · Drive จำกัด ~3 MB จึงอัปเป็น 128 kbps
- เสียงประกอบ: `code/thipchang_sfx.py` สังเคราะห์ (ปืน ฉีกกระดาษ น้ำหยด ฆ้อง) 0 เครดิต
- รวม: ≈ 2,912 เครดิต

```
Instrumental cinematic Northern Thai Lanna historical score, about 2 minutes 4 seconds, no vocals. Slow tempo around 72 BPM, suspenseful folk-legend mood, with plucked sueng, salo fiddle, breathy bamboo flute, temple gongs, frame drums and war drums, low strings and warm pads; keep the mid range sparse to leave room for a narrator. Energy arc: opens dark with a low drone, a single metallic ping and a soft gong; at 0:08 a calm sueng melody over warm pads (temple at dusk); from 0:24 ominous low drums and tense salo as an army occupies the temple; a light playful pause near 0:31; from 0:38 a hopeful walking sueng melody (a monk visits a hunter); from 0:54 creeping heartbeat drum and tense tremolo, sneaking, building slowly; at 1:14 the music cuts to near silence for a gunshot, then a big hit; from 1:15 driving war drums and low strings, chaos and retreat until 1:23; from 1:23 warm triumphant strings and flute; from 1:33 the mood turns doubtful and reflective, sparse sueng and low pad; from 1:46 the quiet opening motif returns; ends with one final deep gong fading to silence around 2:02.
```

## สร้างคลิปใหม่จากศูนย์ (โฟลเดอร์ build)
```bash
python3 <repo>/code/thipchang_scenes.py scenes          # ฉาก 32 ภาพ + sheet.jpg (~30 วิ)
cp <repo>/examples/thipchang/durs_vo.json .
python3 <repo>/code/thipchang_render.py                  # out/s00..s31.mp4
for f in out/s*.mp4; do echo "file '$PWD/$f'"; done > list.txt && ffmpeg -f concat -safe 0 -i list.txt -c copy video.mp4
python3 <repo>/code/thipchang_sfx.py && python3 <repo>/code/thipchang_mix.py vo.mp3 music.mp3   # → ThipChang_final.mp4
```
