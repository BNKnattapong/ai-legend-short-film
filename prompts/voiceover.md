# เสียงบรรยาย — Google AI Studio

- หน้า: aistudio.google.com → Generate speech → Create new dialog
- โมเดล: Gemini 3.8 Flash TTS · ผู้พูด 1 คน · เสียง **Charon** (Informative, Lower pitch)
- Style:
```
Warm, slightly mysterious Thai folk storyteller, slow pace, clear diction,
like an elder telling a legend by the fire. Pause about one second at every line break.
```
- ใส่บททีละบรรทัด (1 บรรทัด = 1 ช็อต) ตัวเลขเขียนเป็นคำอ่าน
- ดาวน์โหลด .wav แล้วใช้ `code/align.py` แบ่งท่อน — ตรวจช่วงที่ AI อ่านติดกันโดยไม่เว้น
