# ขั้นตอนทั้งหมด ตอนโยนกนคร (4 ธ.ค. 2569) — ไม่มีซับ

สรุปขบวนการทำจริงตั้งแต่เลือกเรื่องจนได้คลิป ใช้เป็นแม่แบบตอนถัดไป

## 1. เลือก (ถามผู้ใช้ 4 ข้อก่อนเริ่ม)
- เนื้อเรื่อง: คลังตำนาน หัวข้อ 5.1 โยนกนคร · สไตล์เล่า: A สารคดีลึกลับ · ภาพ: ภาพนิ่ง AI · เสียง: เลือก AI Studio (Charon) แต่แชทยังไม่เชื่อม Chrome บนคอม → เปลี่ยนเป็น ElevenLabs Duang

## 2. บท
- ข้อมูลจาก Claude Doc หัวข้อ 5.1 แยก ตำนาน / ข้อเท็จจริง / เรื่องเล่าชาวบ้าน (`source-raw.txt`)
- 19 บรรทัด + ช็อตชื่อเรื่อง เปิดด้วยปม เล่าสองฉบับ (ตำนานปลาไหลเผือก vs พงศาวดารแผ่นดินไหว) ปิดด้วยคำถามวนกลับ (`script.md`)

## 3. เสียงพากย์ — ElevenLabs
- Flow: `f57Hcau4AyNPQAxq2hZv` · `eleven_v4` · Duang (`jucSqawHKM1rUNf78oZQ`) · `generations_count=1`
- เก็บจริง **1,160 เครดิต** (ประเมิน 1,160) — มากกว่าจำนวนตัวอักษร เพราะนับแท็กอารมณ์และ `[pause]` ด้วย · ยาว 67.5 วิ
- ดาวน์โหลด `full_res_url` ด้วย curl ได้ (เปิดโดเมน `elevenlabsusercontent.com` ไว้แล้ว)

## 4. Timing — Scribe (0 เครดิต)
- `creative_transcribe_audio` ต่อจาก node เสียง → `words` มี token `[pause]` อยู่ในผลด้วย แบ่งบรรทัดตาม `[pause]` ได้ตรงทันที
- silencedetect ใช้แบ่งไม่ได้รอบนี้ (ช่วงเงียบสั้นกว่า 0.35 วิ) → ใช้ Scribe อย่างเดียว
- `durs_vo.json`: ช็อต k เริ่ม 0.3 + เวลาเริ่มบรรทัด k, ช็อตสุดท้าย +0.9 วิ, ชื่อเรื่อง 4.5 วิ → รวม 73.14 วิ

## 5. เพลง — ElevenLabs
- `eleven_music_v2_5` 1 เวอร์ชัน · ประเมิน 1,650 เก็บจริง **900 เครดิต** · ยาว 76 วิ · พรอมต์ด้านล่าง
- มิกซ์: `python3 code/yonok_mix.py vo.mp3 music.mp3` (แบบ `aifa_mix.py`) → −14 LUFS

## 6. ภาพ — Google Flow (Nano Banana 2.1, **0 เครดิต**)
- flow.google.com → โปรเจกต์ใหม่ → แถบพรอมต์ โหมด **รูปภาพ** · **9:16** · Nano Banana 2.1 · x1 (ขึ้น "0 เครดิต")
- Flow ไม่มี System instruction → ต่อท้ายสไตล์ในทุกพรอมต์ (`lanna-ai-film-pipeline/examples/yonok/flow_image_prompts.json`)
- พิมพ์พรอมต์ → คลิกส่ง → ส่งช็อตถัดไปได้ทันที ไม่ต้องรอ (20 ภาพเสร็จใน ~1 นาที) ด้วย Claude in Chrome
- ดาวน์โหลด: ปุ่ม "ดาวน์โหลด" ของแต่ละรายการ (ลิสต์เป็นแบบ virtualized ต้อง scroll ทีละช่วง) → ไฟล์ลง ~/Downloads ชื่อตามเนื้อหา (ไม่มีเลขช็อต) → ขอสิทธิ์โฟลเดอร์ Downloads → stage → เปลี่ยนชื่อเป็น `s01–s20.jpg`
- ไฟล์ที่ได้ 768×1376 (เล็กกว่า 1080×1920) — ถ้าทำตัวจริงให้หาตัวเลือก 2K ตอนดาวน์โหลด

## 7. ตัดต่อ — **ไม่มีซับ**
- `lanna-ai-film-pipeline/examples/yonok/shots.json` ไม่มีคีย์ `subtitle` (บทเก็บไว้ในคีย์ `narration` ซึ่งไม่ถูกวาด) → `make_overlays.py` ทำเฉพาะป้ายและชื่อเรื่อง
- `make_overlays.py` → `render.py` 2 ช่วงขนานกัน (0–1100, 1100–2194) → concat + mux กับ `mix.wav` → `Yonok_noSubs.mp4` (1080×1920, 30 fps, 1:13)
- Ken Burns ทุกช็อต + กล้องสั่นช็อต 10, 11, 15

## 8. เก็บไฟล์
- Google Drive โฟลเดอร์ Sound: `Yonok_VO_Duang_2026-12-04.mp3`, `Yonok_music_ElevenLabs_2026-12-04.mp3`
- mp4 ส่งในแชท (ไม่ commit ไฟล์ mp4/mp3/wav)

## เครดิตรวม
ElevenLabs 2,060 (เสียง 1,160 + เพลง 900) · Scribe 0 · Google Flow ภาพ 0

## ยังไม่ได้ทำ (ทางเลือก)
- ทำให้ภาพขยับด้วย Veo 3.1 Lite ใน Flow ≈ 200 เครดิต Flow — motion prompts เตรียมไว้ใน `lanna-ai-film-pipeline/examples/yonok/motion_prompts.json`

## พรอมต์เพลง
```
Instrumental cinematic Northern Thai Lanna mystery documentary score, about 1 minute 16 seconds, no vocals. Slow tempo around 72 BPM, dark and mysterious, with plucked sueng, salo fiddle, breathy bamboo flute, temple gongs, deep frame drums, low strings, water and wind ambience, warm pads; keep the mid range sparse to leave room for a narrator. Energy arc: 0:00 opens with a low drone, dripping water and one dark sueng pluck; 0:09 a slow warm sueng melody with soft frame drum like a long migration, building gently to 0:25; 0:25 sudden hush, eerie high salo harmonics and rippling water, uneasy; 0:35 deep rumbling drums and low strings swelling into a huge crash at 0:38 like an earthquake, then collapse; 0:42 lonely flute over still water, somber; 0:48 steady serious low strings and a slow heartbeat drum, like reading an old chronicle; 0:59 the opening sueng motif returns, questioning and unresolved; 1:08 one final deep temple gong and a long fade to silence by 1:16.
```
