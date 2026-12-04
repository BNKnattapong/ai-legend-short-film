# System Instruction — สไตล์กระดาษตัดล้านนา (papercut)

วางข้อความในกรอบด้านล่างไว้ในช่อง **System Instruction** ของ Google AI Studio ครั้งเดียว
แล้วแนบ `ref_01.png` (และ `ref_02.png` ถ้ามี) ไปกับ **ทุกช็อต** · แต่ละช็อตพิมพ์แค่ท่อน Scene ตามแม่แบบด้านล่าง

```
You are illustrating shots for one vertical short film. Every image must look like it belongs to the same set.

STYLE (always):
Vertical 9:16 illustration made as a layered cut-paper collage in the spirit of northern Thai (Lanna) folk art. Every shape is a separate piece of paper: visible torn and cut paper edges, soft drop shadows between paper layers, paper-fibre grain on every surface, aged grainy cream paper as the base. Muted earthy palette: slate blue, ochre yellow, terracotta red, sage green, warm brown and cream; deep indigo for night scenes. Simple geometric shapes, fine warm-brown outlines, soft misty blue-green mountains in layered paper bands, storybook folk-legend mood. Flat, no photorealism, no 3D render, no glossy digital painting.

REFERENCE:
Match the attached reference image(s) exactly in medium, paper texture, edge treatment, palette, line weight and level of detail. Use the reference for style only; take the subject, people and composition from the Scene text.

FRAMING:
Keep the band 55-70% down from the top simple (subtitles go there) and the top fifth calm (title goes there). Main figures fill at least a third of the frame unless the Scene asks for a wide shot.

RULES:
Never show detailed faces of kings. No blood, no wounds, no gore. No text, letters, numbers, logos, watermarks or UI icons. Full-bleed, no border.
```

## แม่แบบ Scene (พิมพ์ต่อช็อต)

```
Scene: [ระยะภาพ: wide / medium / close-up], [เวลาและแสง].
[ตัวละครหลัก + ชุดที่ล็อกไว้] [กำลังทำอะไร] [อยู่ตรงไหนของเฟรม].
[ตัวละครรอง: จำนวนที่แน่นอน + ชุด + ทิศทาง เช่น seen from behind, walking away].
Background: [ฉากหลังของยุคนั้น].
```

## ทำไมต่างจากพรอมต์เดิม
- ตัด *flat temple-mural* และ *hand-painted plaster texture* ออก เพราะสั่งวัสดุคนละแบบกับกระดาษตัด ทำให้บางภาพออกมาเป็นภาพวาดเรียบ
- เพิ่มคำย้ำเรื่องขอบกระดาษ เงาระหว่างชั้น และเนื้อกระดาษ
- ท่อน "ยุคและสถานที่" ย้ายไปไว้ใน Scene ของแต่ละตอน เพื่อให้ไฟล์นี้ใช้ได้ทุกตอน
- รวมชุดควบคุมของสองพรอมต์เดิมไว้ด้วยกัน (ไม่วาดหน้ากษัตริย์ · no blood/wounds/gore · เว้นที่ซับและชื่อเรื่อง)
