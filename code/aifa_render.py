"""Shot table for อ้ายฟ้า ไส้ศึกแห่งหริภุญไชย — reuses render.py (run from a build folder: python3 <repo>/code/aifa_render.py [stills|times|only N..])."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from aifa_scenes import *

C = (0.5, 0.5)
_cache = {}
SCENES = {
    "wall": lambda: a_wall(), "gate": lambda: a_gate(), "sword": lambda: a_sword(), "offer": lambda: a_offer(),
    "portrait": lambda: a_portrait(), "merchants": lambda: a_merchants(), "mangrai": lambda: a_mangrai(), "map": lambda: a_map(),
    "night": lambda: a_night_leave(), "bow": lambda: a_court_bow(), "beside": lambda: a_beside(), "office": lambda: a_office(),
    "candle": lambda: a_candle(), "dig": lambda: a_dig(), "canal": lambda: a_canal_map(), "logs": lambda: a_logs(),
    "ruined": lambda: a_ruined(), "blocked": lambda: a_gate_blocked(), "point": lambda: a_point(), "angry": lambda: a_angry(),
    "scrolls": lambda: a_scrolls(), "army": lambda: a_army(), "idle": lambda: a_idle(), "battle": lambda: a_battle_map(),
    "burn": lambda: a_burn(), "flee": lambda: a_flee(), "rule": lambda: a_rule(), "cm_wide": lambda: a_chiangmai(),
    "cm_close": lambda: a_chiangmai(close=True), "canal_today": lambda: a_canal_today(), "back": lambda: a_back(),
    "title": lambda: a_title(),
}
def bg(key):
    if key not in _cache: _cache[key] = (SCENES[key](), None)
    return _cache[key]

LAB = (540, 330)
SHOTS = [
    dict(t="อาณาจักรเก่าแก่กว่าหกร้อยปี...", s="wall", kb=(1.0, 1.12, (0.5, 0.5), (0.55, 0.62)), dmin=3.0),
    dict(t="ล่มสลาย เพราะคนคนเดียว", s="gate", kb=(1.0, 1.1, (0.5, 0.6), (0.5, 0.68)), tr="cut"),
    dict(t="เขาไม่ได้ถือดาบ ไม่ได้นำทัพ", s="sword", kb=(1.0, 1.08, C, (0.45, 0.6)), tr="cut"),
    dict(t="อาวุธของเขา|คือความไว้ใจของกษัตริย์", s="offer", kb=(1.0, 1.1, (0.5, 0.6), (0.5, 0.55))),
    dict(t="ชื่อของเขาคือ อ้ายฟ้า", s="portrait", kb=(1.08, 1.18, (0.5, 0.42), (0.5, 0.38)), tr="cut", dmin=3.0,
         label=("อ้ายฟ้า", "ไส้ศึกแห่งหริภุญไชย", (540, 1500))),
    dict(t="เรื่องเริ่มที่เมืองฝาง|เมื่อพ่อค้าจากหริภุญไชยมาค้าขาย", s="merchants", kb=(1.0, 1.06, (0.4, 0.62), (0.6, 0.6)), tr="tear"),
    dict(t="พญามังรายได้ยินว่า|เมืองนั้นมั่งคั่งนัก", s="mangrai", kb=(1.0, 1.1, (0.5, 0.6), (0.6, 0.65)),
         label=("พญามังราย", "เมืองฝาง", LAB)),
    dict(t="แต่กำแพงหริภุญไชยแข็งแรง|ตีตรง ๆ ยากจะแตก", s="map", kb=(1.0, 1.05, (0.5, 0.45), (0.55, 0.6)), anim=lambda ex: map_route_anim(), tr="cut", dmin=3.6),
    dict(t="พงศาวดารเล่าว่า|พระองค์จึงส่งคนคนหนึ่งเข้าไปแทน", s="night", kb=(1.0, 1.08, (0.5, 0.6), (0.55, 0.65))),
    dict(t="อ้ายฟ้าเข้าไปรับใช้พญายีบา|กษัตริย์แห่งหริภุญไชย", s="bow", kb=(1.08, 1.0, (0.5, 0.55), C), tr="cut",
         label=("พญายีบา", "กษัตริย์องค์สุดท้ายแห่งหริภุญไชย", LAB)),
    dict(t="ไม่นาน เขาก็ได้เป็นขุนนาง|ที่กษัตริย์ไว้ใจที่สุด", s="beside", kb=(1.0, 1.1, (0.55, 0.6), (0.65, 0.55))),
    dict(t="ยุคนี้ ไส้ศึกในบริษัท|อย่างมากก็แค่แอบส่งข้อมูลให้คู่แข่ง", s="office", kb=(1.0, 1.06, (0.45, 0.6), (0.55, 0.58)), tr="tear"),
    dict(t="แต่อ้ายฟ้า...|ทำสิ่งที่แนบเนียนกว่านั้น", s="candle", kb=(1.0, 1.1, (0.5, 0.5), (0.45, 0.42)), tr="tear", dmin=3.2),
    dict(t="หน้าแล้ง เขาเกณฑ์ชาวบ้าน|ไปขุดเหมืองกลางแดด", s="dig", kb=(1.0, 1.08, (0.5, 0.55), (0.5, 0.65))),
    dict(t="ขุดเชื่อมแม่น้ำปิงเข้ากับแม่น้ำกวง|ยาวราว ๓๖ กิโลเมตร", s="canal", kb=(1.0, 1.05, (0.5, 0.45), (0.5, 0.5)), anim=lambda ex: canal_anim(), tr="cut", dmin=4.0,
         label=("เหมืองอ้ายฟ้า", "ยาวราว ๓๖ กิโลเมตร", (640, 1580))),
    dict(t="หน้าฝน เขาสั่งลากซุงผ่านนา|อ้างว่าจะสร้างคุ้มใหม่ให้กษัตริย์", s="logs", kb=(1.0, 1.08, (0.45, 0.65), (0.6, 0.65)), tr="cut"),
    dict(t="ต้นข้าวที่กำลังงาม|ถูกเหยียบพังทั้งทุ่ง", s="ruined", kb=(1.1, 1.0, (0.5, 0.7), C)),
    dict(t="ใครจะไปร้องทุกข์กับกษัตริย์ ถูกห้าม|ต้องมาร้องกับอ้ายฟ้าแทน", s="blocked", kb=(1.0, 1.08, (0.5, 0.6), (0.5, 0.55)), tr="cut"),
    dict(t="และทุกครั้ง เขาจะบอกว่า...|นี่คือคำสั่งของพญายีบา", s="point", kb=(1.0, 1.1, (0.4, 0.6), (0.6, 0.45))),
    dict(t="ความโกรธทั้งหมด ไม่ได้พุ่งไปที่อ้ายฟ้า|แต่พุ่งไปที่กษัตริย์", s="angry", kb=(1.0, 1.1, (0.5, 0.7), (0.5, 0.4)), tr="cut", dmin=3.6),
    dict(t="ตำนานบางฉบับว่าเขาทำอยู่สองปี|บางฉบับว่าเกือบเจ็ดปี", s="scrolls", kb=(1.0, 1.08, (0.5, 0.5), (0.5, 0.45)), tr="tear",
         label=("๒ ปี หรือ ๗ ปี?", "บันทึกแต่ละฉบับไม่ตรงกัน", (540, 1550))),
    dict(t="แล้ววันนั้นก็มาถึง|ทัพพญามังรายประชิดเมือง", s="army", kb=(1.0, 1.1, (0.5, 0.6), (0.5, 0.55)), tr="cut", shake=True),
    dict(t="ชาวเมืองที่เคยเหนื่อย เคยเสียนา...|ไม่มีใครอยากจับดาบ", s="idle", kb=(1.0, 1.08, (0.45, 0.7), (0.55, 0.72))),
    dict(t="อ้ายฟ้าลวงให้ทัพหริภุญไชย|ออกไปตั้งรับด้านหน้า", s="battle", kb=(1.0, 1.04, (0.5, 0.45), (0.5, 0.42)), anim=lambda ex: battle_anim(0), tr="cut", dmin=3.4),
    dict(t="ขณะที่พญามังราย|บุกเข้าทางด้านหลัง", s="battle", kb=(1.04, 1.08, (0.5, 0.42), (0.55, 0.5)), anim=lambda ex: battle_anim(1), shake=True, dmin=3.2),
    dict(t="หริภุญไชยแตก ในปี ๑๘๒๔|บางคัมภีร์ว่า ๑๘๓๕", s="burn", kb=(1.0, 1.08, (0.5, 0.55), (0.5, 0.5)), tr="cut",
         label=("พ.ศ. ๑๘๒๔", "ชินกาลมาลีปกรณ์ว่า ๑๘๓๕", LAB)),
    dict(t="พญายีบาหนีไปเมืองเขลางค์|หรือลำปางในวันนี้", s="flee", kb=(1.0, 1.08, (0.6, 0.65), (0.45, 0.7)),
         label=("เขลางค์นคร", "ลำปางในปัจจุบัน", LAB)),
    dict(t="ส่วนอ้ายฟ้า|ได้รับแต่งตั้งให้ปกครองหริภุญไชยแทน", s="rule", kb=(1.0, 1.1, (0.5, 0.45), (0.5, 0.42)), tr="cut"),
    dict(t="จุดจบของหริภุญไชย|คือจุดเริ่มต้นของล้านนา", s="cm_wide", kb=(1.0, 1.06, (0.5, 0.5), (0.5, 0.55)), tr="tear"),
    dict(t="ไม่กี่ปีต่อมา พญามังราย|สร้างเมืองใหม่ชื่อ เชียงใหม่", s="cm_close", kb=(1.0, 1.06, (0.5, 0.6), (0.5, 0.65)), tr="cut",
         label=("เชียงใหม่", "พ.ศ. ๑๘๓๙", LAB)),
    dict(t="ทุกวันนี้ เหมืองที่ขุดด้วยหยาดเหงื่อชาวบ้าน|ว่ากันว่ายังมีน้ำไหลอยู่", s="canal_today", kb=(1.0, 1.08, (0.5, 0.7), (0.5, 0.6)), tr="tear", dmin=3.8),
    dict(t="คนที่ทำลายอาณาจักร|ทิ้งสายน้ำที่ยังเลี้ยงนามาถึงวันนี้", s="gate", kb=(1.1, 1.2, (0.5, 0.68), (0.5, 0.7)), tr="cut", dmin=3.6),
    dict(t="แล้วคุณคิดว่า อ้ายฟ้า...|คือคนทรยศ หรือวีรบุรุษ?", s="back", kb=(1.0, 1.08, (0.5, 0.5), (0.5, 0.45)), dmin=4.2),
    dict(t="", s="title", kb=(1.12, 1.0, (0.5, 0.45), C), title=True, dmin=4.5),
]

R.SHOTS = SHOTS
R.bg = bg
R.TITLE, R.TITLE_SUB = "อ้ายฟ้า", "ไส้ศึกแห่งหริภุญไชย · ลำพูน"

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
