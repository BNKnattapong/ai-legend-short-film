# ElevenLabs — เสียงพากย์และเพลง ตอนบ่อน้ำทิพย์ดอยขะม้อ

## เสียงพากย์
- โมเดล `eleven_v4` · เสียง "Duang – Deep, Engaging Storyteller" (ไทย ชายวัยกลางคน) · ใช้เทค 1 (ยาว 98.3 วิ)
- บทพากย์ = บรรทัดใน `script.md` ใส่ `…` ตรงจุดเว้นจังหวะ, `[pause]` ท้ายทุกบรรทัด และแท็กอารมณ์ตรงจุดที่เปลี่ยน:
  - เปิดเรื่อง `[softly] [mysterious]` · สถานที่/ตำนาน `[warmly]` · ช็อตตู้เย็น `[lightly]` · น้ำพุ่ง `[awed]` · คำทำนาย `[reverent]` · ข้อห้าม `[mysterious]` · ปิด `[softly]`

## เพลง (`eleven_music_v2_5`)
```
Instrumental cinematic Northern Thai Lanna folk score, about 2 minutes 50 seconds, no vocals. Slow tempo around 70 BPM, mysterious and reverent, with plucked sueng, salo fiddle, breathy bamboo flute, soft temple gongs and small bells, low strings and warm pads, gentle water and wind ambience; keep the mid range sparse to leave room for a narrator. Energy arc: opens dark and suspenseful with a single pluck and low drone, grows into a gentle walking sueng melody, thins to a dry tense drone, then rises with strings and bright bells to a radiant swell around the middle, settles into serene gongs, builds into a stately processional with frame drums in the second half, and ends with the opening flute motif and one final deep gong fading to silence.
```
ได้ไฟล์ 170 วิ (สั่ง 4 เวอร์ชัน สำเร็จ 1) ตัดให้เหลือ 2:05 ด้วย fade ใน `khamo_mix.py`

## ไฟล์ timing
- `vo_segs.json` — [เริ่ม, จบ] ของแต่ละบรรทัดในไฟล์เสียงพากย์ (จาก `khamo_align.py`)
- `durs_vo.json` — ความยาวช็อตทั้ง 31 ช็อต (0.3 + บรรทัด + 0.6 วิ, ช็อตชื่อเรื่อง 4.5 วิ)
