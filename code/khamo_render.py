"""Shot table for บ่อน้ำทิพย์ดอยขะม้อ — reuses render.py (run from a build folder: python3 <repo>/code/khamo_render.py [stills|times])."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from khamo_scenes import *

C = (0.5, 0.5)
_cache = {}
def bg(key):
    if key not in _cache:
        fn = {
            "well": lambda: (k_well(), None),
            "well_warm": lambda: (k_well(warm=True), None),
            "woman": lambda: (k_woman(), None),
            "woman_rope": lambda: (k_woman(rope=True), None),
            "vessel": lambda: (k_vessel(), None),
            "vessel_stream": lambda: (k_vessel(stream=True), None),
            "hill": lambda: (k_hill(), None),
            "hill_dawn": lambda: (k_hill("dawn"), None),
            "hill_sunset": lambda: (k_hill("sunset"), None),
            "buddha": lambda: (k_buddha_ridge(), None),
            "alms": lambda: (k_alms(), None),
            "sun": lambda: (k_hot_sun(), None),
            "dry": lambda: (k_hot_sun(dry_hill=True), None),
            "disciples": lambda: (k_disciples(), None),
            "fridge": lambda: (k_fridge(), None),
            "hands": lambda: (k_hands(), None),
            "thumb": lambda: k_thumb(),
            "spring": lambda: k_spring(),
            "radiance": lambda: (k_radiance(), None),
            "pool": lambda: k_pool(),
            "section": lambda: (k_section(), None),
            "dry_well": lambda: (k_dry_well(), None),
            "chedi": lambda: (k_chedi(), None),
            "proc0": lambda: (k_procession(0), None),
            "proc1": lambda: (k_procession(1), None),
            "map": lambda: (k_map(), None),
            "stairs": lambda: (k_stairs(), None),
            "steep": lambda: (k_stairs(steep=True), None),
        }[key]
        _cache[key] = fn()
    return _cache[key]

LAB = (540, 330)
def secs(a):
    """render.frame passes normalised u (0..1); khamo anims expect seconds."""
    return lambda img, u, D: a(img, u * D, D)
SHOTS = [
    dict(t="บ่อน้ำบนยอดดอยแห่งนี้...", s="well", kb=(1.0, 1.12, (0.5, 0.55), (0.5, 0.72)), dmin=3.0),
    dict(t="ผู้หญิง ห้ามลงไปตักน้ำเด็ดขาด", s="woman", kb=(1.0, 1.1, (0.45, 0.6), (0.38, 0.62)), tr="cut"),
    dict(t="แต่น้ำจากบ่อนี้|ถูกใช้ในพิธีราชาภิเษกของกษัตริย์ไทย", s="vessel", kb=(1.12, 1.0, (0.5, 0.62), C), tr="cut", dmin=3.8),
    dict(t="เรื่องนี้เกิดขึ้นบนดอยลูกหนึ่ง|ในจังหวัดลำพูน", s="hill", kb=(1.0, 1.06, (0.5, 0.62), (0.5, 0.48))),
    dict(t="ชื่อของมันคือ ดอยขะม้อ", s="hill", kb=(1.06, 1.16, (0.5, 0.48), (0.5, 0.42)), tr="cut",
         label=("ดอยขะม้อ", "ตำบลมะเขือแจ้ อำเภอเมือง จังหวัดลำพูน", LAB)),
    dict(t="ตำนานพระเจ้าเลียบโลกเล่าว่า|พระพุทธองค์เคยเสด็จมาที่นี่", s="buddha", kb=(1.0, 1.08, (0.45, 0.6), (0.6, 0.62))),
    dict(t="ทรงแวะฉันอาหาร|บนยอดดอยลูกนี้", s="alms", kb=(1.0, 1.1, C, (0.5, 0.6))),
    dict(t="แล้วทรงกระหายน้ำ", s="sun", kb=(1.0, 1.12, (0.5, 0.4), (0.5, 0.3)), dmin=2.6),
    dict(t="พระสาวกออกตามหาน้ำ|แต่หาเท่าไหร่ก็ไม่พบ", s="disciples", kb=(1.0, 1.08, (0.4, 0.62), (0.6, 0.62))),
    dict(t="ยุคนี้หิวน้ำ|แค่เดินไปเปิดตู้เย็น", s="fridge", kb=(1.0, 1.06, (0.45, 0.6), (0.55, 0.58)), tr="tear"),
    dict(t="แต่บนยอดดอยวันนั้น...|ไม่มีน้ำแม้แต่หยดเดียว", s="dry", kb=(1.08, 1.0, C, C), tr="tear", dmin=3.4),
    dict(t="พระพุทธองค์จึงทรงตั้งพระอธิษฐาน", s="hands", kb=(1.0, 1.12, (0.5, 0.55), (0.5, 0.5))),
    dict(t="แล้วใช้นิ้วหัวแม่มือ|กดลงตรงที่ประทับ", s="thumb", kb=(1.0, 1.04, C, C), anim=lambda ex: secs(thumb_anim(ex)), tr="cut", dmin=3.4),
    dict(t="เมื่อยกนิ้วขึ้น|น้ำก็พวยพุ่งขึ้นมา", s="spring", kb=(1.0, 1.06, (0.5, 0.6), (0.5, 0.5)), anim=lambda ex: secs(spring_anim(ex)), tr="cut", shake=True, dmin=3.4),
    dict(t="พระองค์ทรงทำนายว่า|ที่นี่จะเป็นสถานที่ศักดิ์สิทธิ์", s="radiance", kb=(1.1, 1.0, (0.5, 0.45), C)),
    dict(t="และน้ำนี้|จะถูกนำไปใช้ในพิธีสำคัญ", s="vessel_stream", kb=(1.0, 1.08, (0.5, 0.55), (0.5, 0.62))),
    dict(t="จึงได้ชื่อว่า บ่อน้ำทิพย์", s="pool", kb=(1.0, 1.1, C, C), anim=lambda ex: secs(ripple_anim(ex)), dmin=3.0,
         label=("บ่อน้ำทิพย์", "ตามตำนานพระเจ้าเลียบโลก", LAB)),
    dict(t="ทุกวันนี้ บ่อเป็นโพรงลึกหกเมตร|กว้างสามเมตร", s="section", kb=(1.0, 1.06, (0.5, 0.5), (0.5, 0.55)), tr="tear",
         label=("ลึก ๖ เมตร · กว้าง ๓ เมตร", "ขนาดโพรงบ่อน้ำทิพย์", (540, 250))),
    dict(t="และมีข้อห้ามว่า|ผู้หญิงห้ามลงไปตักน้ำ", s="woman_rope", kb=(1.0, 1.08, (0.5, 0.6), (0.45, 0.62))),
    dict(t="เพราะเชื่อกันว่า|น้ำจะแห้งเหือดหายไป", s="dry_well", kb=(1.0, 1.1, C, (0.5, 0.65)), dmin=3.0),
    dict(t="แล้วคำทำนายนั้น...|เป็นจริงหรือไม่?", s="hill_dawn", kb=(1.0, 1.08, (0.5, 0.55), (0.5, 0.45)), tr="tear", dmin=3.4),
    dict(t="ทุกปี น้ำทิพย์จากที่นี่|ใช้สรงพระบรมธาตุหริภุญชัย", s="chedi", kb=(1.0, 1.08, (0.5, 0.55), (0.5, 0.45)), tr="cut",
         label=("พระบรมธาตุหริภุญชัย", "พระธาตุคู่บ้านคู่เมืองลำพูน", LAB)),
    dict(t="ปี ๒๔๕๓|พระราชพิธีบรมราชาภิเษก รัชกาลที่ ๖", s="proc0", kb=(1.0, 1.06, (0.4, 0.6), (0.55, 0.6)),
         label=("พ.ศ. ๒๔๕๓", "รัชกาลที่ ๖", LAB)),
    dict(t="ปี ๒๔๖๘|รัชกาลที่ ๗", s="proc1", kb=(1.06, 1.0, (0.55, 0.6), (0.45, 0.6)), tr="cut",
         label=("พ.ศ. ๒๔๖๘", "รัชกาลที่ ๗", LAB)),
    dict(t="ปี ๒๔๙๓|รัชกาลที่ ๙ ทรงสรงน้ำมุรธาภิเษก", s="vessel", kb=(1.0, 1.1, C, (0.5, 0.6)), tr="cut",
         label=("พ.ศ. ๒๔๙๓", "รัชกาลที่ ๙", LAB)),
    dict(t="ปี ๒๕๖๒ น้ำทิพย์ถูกส่งไป|รวมกับน้ำอีก ๗๖ จังหวัด", s="map", kb=(1.0, 1.04, (0.5, 0.5), (0.5, 0.48)), anim=lambda ex: secs(map_anim()), tr="cut", dmin=4.4,
         label=("พ.ศ. ๒๕๖๒", "รวมกับน้ำอีก ๗๖ จังหวัด", (680, 1520))),
    dict(t="ทุกวันนี้ ใครอยากเห็นบ่อนี้|ต้องเดินขึ้นบันได ๑,๗๔๙ ขั้น", s="stairs", kb=(1.0, 1.04, (0.5, 0.6), (0.5, 0.5)), anim=lambda ex: secs(stairs_anim()), tr="tear", dmin=4.2,
         label=("๑,๗๔๙ ขั้น", "ใช้เวลาเดิน ๑–๒ ชั่วโมง", (300, 1500))),
    dict(t="ช่วงสุดท้ายชันที่สุด|อีกกว่า ๔๐๐ ขั้น", s="steep", kb=(1.0, 1.08, (0.5, 0.65), (0.6, 0.45))),
    dict(t="นิ้วเดียวของพระพุทธองค์...|ทำให้บ่อนี้ไม่เคยแห้ง", s="pool", kb=(1.1, 1.2, C, C), anim=lambda ex: secs(ripple_anim(ex)), tr="tear", dmin=3.6),
    dict(t="ส่วนข้อห้ามข้อนั้น...|ยังถูกเล่าสืบต่อมาจนถึงวันนี้", s="well_warm", kb=(1.1, 1.22, (0.5, 0.7), (0.5, 0.72)), dmin=4.2),
    dict(t="", s="hill_sunset", kb=(1.12, 1.0, (0.5, 0.45), C), title=True, dmin=4.5),
]

R.SHOTS = SHOTS
R.bg = bg
R.TITLE, R.TITLE_SUB = "บ่อน้ำทิพย์", "ดอยขะม้อ · อำเภอเมือง · ลำพูน"

if os.environ.get("STYLE") == "pixel":
    from styles import pixel_video
    R.STYLE = pixel_video

if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        os.makedirs("stills", exist_ok=True)
        for i, sh in enumerate(SHOTS):
            D = R.dur(sh); R.frame(i, D * 0.7).resize((360, 640)).save(f"stills/f{i:02d}.jpg", quality=85)
    elif sys.argv[1:] == ["times"]:
        print(round(sum(R.dur(s) for s in SHOTS), 2), [R.dur(s) for s in SHOTS])
    elif sys.argv[1:2] == ["only"]:
        R.render(only={int(x) for x in sys.argv[2:]})
    else:
        R.render()
