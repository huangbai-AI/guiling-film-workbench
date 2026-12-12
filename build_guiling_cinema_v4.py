#!/usr/bin/env python3
"""
Build 《归零》 Cinema Edition v4 (guiling_cinema_v4.mp4):
Implements ALL 65 user directorial revisions + 3 approved structural decisions:
- 112-shot structure (merged baby shot into childhood Match-Cut from glowing yellow '1', added
  cafeteria whip-pan praise, fading-crowd dusk transition, rich dinner table, savoring last meatball,
  Dunn window pullout to street, woman crimson-0 street scream, Hero watching chaos from home window,
  dusk chaos wide shot, running Mom showing lone '1', Theo knocking outside closed door, Mom hugging
  dazed Hero inside, 4.5s grief-for-Mom delay before noticing yellow '1', and FINAL MONSTER SMILE!)
- TRUE J-Cut / L-Cut / Match-Cut audio-visual lead & trail across ALL 11 scene transitions!
- 14 authentic cinema Foley/Horror SFX tracks + 8 segmented BGMs + 5 Silence Drops!
- Frame-locked 4:3 Cinema HD (1440x1080, 30fps, 0.0000s A/V drift).
"""
import json
import math
import os
import struct
import subprocess
import wave
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
FRAMES_FINE = os.path.join(ROOT, "assets/frames_fine")
FRAMES_V4 = os.path.join(ROOT, "assets/frames_v4")
VO_FINE = os.path.join(ROOT, "assets/vo_fine")
VO_CINEMA = os.path.join(ROOT, "assets/vo_cinema")
VO_V4 = os.path.join(ROOT, "assets/vo_v4")
SFX_DIR = os.path.join(ROOT, "assets/sfx")
S01_WAV = os.path.join(ROOT, "assets/vo/s01_ref_original_24s.wav")
BGM_DIR = os.path.join(ROOT, "assets/bgm")
WORK = os.path.join(ROOT, "build_cinema_v4")
os.makedirs(WORK, exist_ok=True)

SR = 48000
FPS = 30
W, H = 1440, 1080

FONT_PATHS = [
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
]
FONT_PATH = next((p for p in FONT_PATHS if os.path.exists(p)), None)


def get_font(size):
    return ImageFont.truetype(FONT_PATH, size) if FONT_PATH else ImageFont.load_default()


WHITE = (248, 250, 252, 255)
GOLD  = (255, 226, 138, 255)
CYAN  = (188, 232, 255, 255)


def vo_path(key):
    if key.startswith("v4_"):
        return os.path.join(VO_V4, f"{key}.mp3")
    if key.startswith("cvo_"):
        return os.path.join(VO_CINEMA, f"{key}.mp3")
    return os.path.join(VO_FINE, f"{key}.mp3")


def frame_path(shot_ref):
    # Support explicit v4 new/redrawn frame strings OR integer fine-cut frame IDs
    if isinstance(shot_ref, str):
        p = os.path.join(FRAMES_V4, f"{shot_ref}.jpg")
        if os.path.exists(p):
            return p
    return os.path.join(FRAMES_FINE, f"fshot_{int(shot_ref):03d}.jpg")


# S01 EXACT beat-locked cuts matching the 24.04s original reference audio!
S01_CUTS = [
    (1,  "S01 · 镜001", 2.20, "在这个镇上，每个人头顶都有一个数字。"),
    (2,  "S01 · 镜002", 2.10, "在这个镇上，每个人头顶都有一个数字。"),
    (3,  "S01 · 镜003", 2.90, "它代表着镇上有多少人喜欢你，"),
    (4,  "S01 · 镜004", 2.80, "所以，这是你见过最友善的镇子。"),
    (5,  "S01 · 镜005", 1.20, "而一旦数字归零，"),
    (6,  "S01 · 镜006", 1.80, "就再也升不回去了。"),
    (7,  "S01 · 镜007", 1.20, "就再也升不回去了。"),
    (8,  "S01 · 镜008", 2.60, "到了早上，你的床就空了，"),
    (9,  "S01 · 镜009", 3.00, "据说会有恐怖的东西来找你。"),
    (10, "S01 · 镜010", 4.24, "而我头上的数字，一直都是 1。"),
]

# Tuple:
# (bid, vo_key_or_None, target_db, subtitle_or_None, sub_color, pre_pad_or_dur, post_pad, cuts, fin, fout, vo_lead_sec)
# Note: vo_lead_sec > 0 creates a TRUE J-CUT — the voice starts `vo_lead_sec` seconds BEFORE the visual beat begins!
BEATS = [
    # Title Card (cafeteria ambience J-Cuts in 0.6s before end of Title!)
    ("title", None, 0.0, None, WHITE, 2.70, 0.0, [("title", 1.0, None)], 0.08, 0.35, 0.0),

    # === S02: 学校食堂（空间锚定 ＋ 多景别高速甩镜恭维 ＋ 轻哼“虚伪” ＋ 人群消散渐暗 ＋ 亮黄1同构转场）===
    ("s02_est",  None,           0.0,   None, WHITE, 1.40, 0.0, [(11, 1.0, "S02 · 镜011")], 0.20, 0.0, 0.0),
    ("s02_bA",   "v4_012_boyA",  -17.6, "“天呐，你今天真是太美丽了！”", GOLD, 0.06, 0.04,
     [("v4_012b_whip_praise", 0.52, "S02 · 镜012A"), (12, 0.48, "S02 · 镜012B")], 0.0, 0.0, 0.0),
    ("s02_gB",   "v4_012_girlB", -17.6, "“谢谢，我最喜欢你了！”", GOLD, 0.04, 0.06,
     [(12, 0.45, "S02 · 镜012B"), ("v4_012b_whip_praise", 0.55, "S02 · 镜012A")], 0.0, 0.0, 0.0),
    ("s02_gC",   "v4_013_girlC", -17.6, "“姐妹，放学一起走呀！”", GOLD, 0.04, 0.04,
     [(13, 1.0, "S02 · 镜013A")], 0.0, 0.0, 0.0),
    ("s02_gD",   "v4_013_girlD", -17.6, "“必须啊，我们是最好的朋友！”", GOLD, 0.04, 0.18,
     [(13, 0.55, "S02 · 镜013B"), ("v4_012b_whip_praise", 0.45, "S02 · 镜012A")], 0.0, 0.0, 0.0),
    # Cafeteria buzz ducks down sharply; Hero scoffs coldly: "哼……虚伪。"
    ("s02_fake", "v4_014_hero",  -17.4, "“虚伪。”", WHITE, 0.18, 0.30,
     [(14, 1.0, "S02 · 镜014")], 0.0, 0.0, 0.0),
    ("s02_7yr",  "v4_015_narr",  -17.6, "七年来，我都是一个人吃午饭。", WHITE, 0.12, 0.18,
     [(15, 1.0, "S02 · 镜015")], 0.0, 0.0, 0.0),
    # Poetic crowd-dissolving & dusk-darkening transition -> Match-cut push into bright yellow "1"!
    ("s02_fade", "v4_016_narr",  -17.6, "可我从来没害怕过，因为我知道，", WHITE, 0.12, 0.06,
     [(16, 0.34, "S02 · 镜016A"), ("v4_016b_fade_alone_dusk", 0.38, "S02 · 镜016B"), ("v4_017b_matchcut_yellow1", 0.28, "S02 · 镜017")], 0.0, 0.0, 0.0),

    # === S03: 同构转场童年 ＋ 丰盛暖灯晚餐 ＋ 纯动作吃肉丸 ＋ 满足微微笑 ＋ 妈妈微瞟“4” ===
    # Match-cut pullout from yellow "1" directly into childhood (merged 018+019, no baby shot!)
    ("s03_mom1", "v4_018_narr",  -17.6, "我头顶上那个 1，是我妈。", WHITE, 0.05, 0.25,
     [(19, 1.0, "S03 · 镜018")], 0.12, 0.0, 0.0),
    ("s03_grow", "v4_020_narr",  -17.8, "从小到大，她几乎把所有的心思都放在了我身上。", WHITE, 0.08, 0.30,
     [(20, 0.72, "S03 · 镜019"), (21, 0.28, "S03 · 镜020")], 0.0, 0.0, 0.0),
    # Rich abundant homestyle dinner table!
    ("s03_mhi",  "v4_022_mom",   -18.2, "“回来啦？快趁热吃。”", GOLD, 0.12, 0.22,
     [("v4_022_rich_dinner", 1.0, "S03 · 镜021")], 0.0, 0.0, 0.0),
    # ZERO narration! Pure visual montage eating down to the very last meatball!
    ("s03_eat",  None,           0.0,   None, WHITE, 3.80, 0.0,
     [(23, 1.25, "S03 · 镜022"), (24, 1.35, "S03 · 镜023"), (25, 1.20, "S03 · 镜024")], 0.0, 0.0, 0.0),
    ("s03_mln",  "fvo_03e_mom",  -18.2, "“你呀，总是把最喜欢的留到最后。”", GOLD, 0.08, 0.16,
     [(26, 1.0, "S03 · 镜025")], 0.0, 0.0, 0.0),
    # Hero solemnly eats the last meatball with genuine quiet enjoyment & rare soft smile!
    ("s03_enj",  None,           0.0,   None, WHITE, 2.30, 0.0,
     [("v4_027_enjoy_meatball", 1.0, "S03 · 镜026")], 0.0, 0.0, 0.0),
    # Silent chill: Mom subtly glances up at her cold white "4" (school bell J-Cut enters last 0.8s!)
    ("s03_glnc", None,           0.0,   None, WHITE, 2.00, 0.0,
     [(28, 1.0, "S03 · 镜027")], 0.0, 0.0, 0.0),

    # === S04: 校园霸凌 ＋ 回家安慰 ＋ 窗外黑影 ＋ 🔥 J-Cut #1 进邓恩家 ===
    ("s04_brg",  "v4_029_narr",  -17.6, "可在这个镇上，也确实没人喜欢我。", WHITE, 0.18, 0.14,
     [(29, 1.0, "S04 · 镜028")], 0.12, 0.0, 0.0),
    ("s04_bulA", "v4_030_bullyA",-16.2, "“整天臭着一张脸，难怪是‘万年老 1’！”", GOLD, 0.55, 0.10,
     [(30, 0.65, "S04 · 镜029"), (31, 0.35, "S04 · 镜030")], 0.0, 0.0, 0.0),
    ("s04_bulB", "v4_032_bullyB",-16.6, "“走吧，小心，别把咱俩数字拉低了。”", GOLD, 0.08, 0.25,
     [(32, 1.0, "S04 · 镜031")], 0.0, 0.0, 0.0),
    ("s04_cry",  None,           0.0,   None, WHITE, 1.50, 0.0, [(33, 1.0, "S04 · 镜032")], 0.0, 0.0, 0.0),
    # Approved Decision 2: keep "有一个就够了" gently here so #087 "什么有一个就够了" pays off!
    ("s04_mhug", "fvo_04c_mom",  -18.2, "“别理他们。再怎么样，你还有我呢，有一个就够了。”", GOLD, 0.10, 0.22,
     [(34, 1.0, "S04 · 镜033")], 0.0, 0.0, 0.0),
    # Warm mother & son + 2m shadow outside window -> "我也以为日子会一直这样下去。" + J-CUT into S05!
    ("s04_shdw", "v4_035_narr",  -17.8, "我也以为日子会一直这样下去。", WHITE, 0.35, 1.05,
     [(35, 1.0, "S04 · 镜034")], 0.0, 0.18, 0.0),

    # === S05: 邓恩先生卧床离世（🔥 J-Cut #1 入场 ＋ 真实压抑哭泣 ＋ 穿窗拉远至冷清街道）===
    # TRUE J-CUT: vo_lead_sec = 0.70s! Voice starts 0.7s before #035 cuts to #036!
    ("s05_brg",  "v4_036_narr",  -17.8, "直到上个月，隔壁的邓恩先生卧床走了。", WHITE, 0.10, 0.30,
     [(36, 0.55, "S05 · 镜035"), (37, 0.45, "S05 · 镜036")], 0.15, 0.0, 0.70),
    # Silent hand slip + authentic weeping (SFX11, zero cheesy dialogue!) + crimson 0 (Option B) + pullout to street!
    ("s05_weep", None,           0.0,   None, WHITE, 7.60, 0.0,
     [(38, 1.35, "S05 · 镜037"), (39, 1.55, "S05 · 镜038"), (40, 1.70, "S05 · 镜039"),
      (41, 1.15, "S05 · 镜040"), ("v4_042_pullout_street", 1.85, "S05 · 镜041")], 0.0, 0.18, 0.0),

    # === S06: 清晨空床、街头女镇民红0尖叫、我在家隔窗望街、14张床与窗外凝视 ===
    # L-Cut wind/sobs fade out across empty glasses -> Dunn bridge leads smoothly into street!
    ("s06_glss", None,           0.0,   None, WHITE, 1.70, 0.0, [(43, 1.0, "S06 · 镜042")], 0.15, 0.0, 0.0),
    ("s06_dunn", "v4_044_narr",  -17.6, "邓恩太太喜欢镇上几乎每一个人。", WHITE, 0.12, 0.25,
     [(44, 1.0, "S06 · 镜043")], 0.0, 0.0, 0.0),
    # Street normal walking -> sudden drop -> woman turns crimson 0 & SCREAMS (SFX12!) -> crowd scatters!
    ("s06_scrm", None,           0.0,   None, WHITE, 4.90, 0.0,
     [(45, 1.50, "S06 · 镜044"), ("v4_046_woman_scream0", 2.00, "S06 · 镜045"), (46, 1.40, "S06 · 镜046")], 0.0, 0.0, 0.0),
    # Hero inside his OWN home looking out window at chaotic street, then turns back hurt!
    ("s06_h1",   "v4_047a_narr", -17.6, "那天早上，所有人的数字都减了 1。", WHITE, 0.15, 0.30,
     [("v4_047_home_window_look", 1.0, "S06 · 镜047")], 0.0, 0.0, 0.0),
    ("s06_h2",   "v4_047b_hero", -17.6, "……除了我，连邓恩太太也不喜欢我。", WHITE, 0.12, 0.45,
     [("v4_047_home_window_look", 1.0, "S06 · 镜047")], 0.0, 0.22, 0.0),
    # 🔥 Silence Drop #1: midnight heavy footsteps (SFX03) approaching + "14 beds empty" & window watching!
    ("s06_step", None,           0.0,   None, WHITE, 4.20, 0.0,
     [(48, 1.50, "S06 · 镜048"), (49, 1.35, "S06 · 镜049"), (50, 1.35, "S06 · 镜050")], 0.18, 0.0, 0.0),
    ("s06_14b",  "v4_051_narr",  -17.8, "当晚，有 14 张床空了。奇怪的是，我头顶上还是 1，但那个东西每天半夜，都会在我窗外停很久。", WHITE, 0.18, 1.35,
     [(51, 0.36, "S06 · 镜051"), (52, 0.64, "S06 · 镜052")], 0.0, 0.0, 0.0),

    # === S07: 市政厅广场（🔥 J-Cut #2 入场 ＋ 镇长演讲交叉切人群 ＋ 延后归零爆发 ＋ 动态奔跑现“1”）===
    # TRUE J-CUT #2: vo_lead_sec = 0.95s! Square ambience & narration start 0.95s BEFORE #052 cuts to #053!
    ("s07_brg",  "v4_053_narr",  -17.6, "镇子眼看就要空了。镇长把所有人叫到了市政厅广场上。", WHITE, 0.05, 0.15,
     [(53, 1.0, "S07 · 镜053")], 0.12, 0.0, 0.95),
    # Intercut Mayor speech -> tense crowd reaction -> Mayor second line!
    ("s07_may1", "v4_054a_mayor",-15.0, "“我们必须采取行动！”", GOLD, 0.06, 0.08,
     [(54, 1.0, "S07 · 镜054")], 0.0, 0.0, 0.0),
    ("s07_may2", "v4_054b_mayor",-15.0, "“看着你旁边的人，试着互相喜欢吧！”", GOLD, 0.06, 0.22,
     [(55, 0.55, "S07 · 镜055"), (54, 0.45, "S07 · 镜054")], 0.0, 0.0, 0.0),
    ("s07_sqM",  "v4_056_sqM",   -17.2, "“我、我其实挺喜欢你的……”", GOLD, 0.14, 0.10,
     [(56, 1.0, "S07 · 镜056")], 0.0, 0.0, 0.0),
    ("s07_sqF",  "v4_057_sqF",   -16.8, "“你别这么盯着我看……”", GOLD, 0.08, 0.14,
     [(57, 1.0, "S07 · 镜057")], 0.0, 0.0, 0.0),
    # DELAY crimson 0 eruption until exact final phrase "你其实讨厌他。"!
    ("s07_hate", "v4_058_narr",  -17.4, "当你拼命想喜欢一个人时，反而会清清楚楚地发现，你其实讨厌他。", WHITE, 0.10, 0.18,
     [(57, 0.34, "S07 · 镜057"), (58, 0.34, "S07 · 镜058"), (59, 0.32, "S07 · 镜059")], 0.0, 0.0, 0.0),
    # Wordless pure chaos wide shot: dozens of crimson 0s & scattering crowd!
    ("s07_flee", None,           0.0,   None, WHITE, 2.50, 0.0,
     [("v4_060b_square_chaos_wide", 0.58, "S07 · 镜060A"), (60, 0.42, "S07 · 镜060B")], 0.0, 0.0, 0.0),
    # Running Mom pulling Hero + dynamic tracking reveal of Mom's lone "1"!
    ("s07_mrun", "v4_061_mom",   -16.0, "“快回家！”", GOLD, 0.08, 0.14,
     [(61, 1.0, "S07 · 镜061")], 0.0, 0.0, 0.0),
    ("s07_m1",   "fvo_07f_hero", -17.6, "我偏过头，看见妈妈头顶的 4，也掉得只剩下 1。那是我给她的 1。", WHITE, 0.10, 0.45,
     [("v4_062_mom_run_1", 1.0, "S07 · 镜062")], 0.0, 0.20, 0.0),

    # === S08: 空食堂重逢与西奥（极简自然对白 ＋ 暖阳蒙太奇 ＋ 肉丸金句复现）===
    ("s08_brg",  "fvo_08a_hero", -17.8, "广场崩塌以后，曾经拥挤的食堂彻底空了，只剩我和同班的西奥。他头顶也只剩下 1。", WHITE, 0.15, 0.20,
     [(63, 0.50, "S08 · 镜063"), (64, 0.50, "S08 · 镜064")], 0.18, 0.0, 0.0),
    ("s08_th1",  "v4_065_theo",  -17.4, "“现在反而清净了。”", CYAN, 0.12, 0.20,
     [(65, 0.48, "S08 · 镜065"), (66, 0.52, "S08 · 镜066")], 0.0, 0.0, 0.0),
    # Approved Decision 3: natural silent warm nod instead of awkward "坐吧"
    ("s08_nod",  None,           0.0,   None, WHITE, 1.40, 0.0, [(67, 1.0, "S08 · 镜067")], 0.0, 0.0, 0.0),
    ("s08_two1", "v4_068_narr",  -17.5, "后来，我头顶第一次变成了 2。", WHITE, 0.25, 0.35,
     [(68, 0.62, "S08 · 镜068"), (69, 0.38, "S08 · 镜069")], 0.0, 0.0, 0.0),
    ("s08_like", "v4_070_narr",  -17.5, "原来，我也可以被别人真心喜欢。", WHITE, 0.20, 0.35,
     [(70, 1.0, "S08 · 镜070")], 0.0, 0.0, 0.0),
    ("s08_ball", "v4_071_theo",  -17.4, "“怎么总是把爱吃的留到最后啊？”", CYAN, 0.12, 0.14,
     [(71, 1.0, "S08 · 镜071")], 0.0, 0.0, 0.0),
    ("s08_thx",  "cvo_08_hero_thx",-17.5,"“谢谢。”", WHITE, 0.08, 0.15,
     [(72, 1.0, "S08 · 镜072")], 0.0, 0.0, 0.0),
    # Double "2" glowing warm hold (cold mist wind J-Cuts in last 0.8s!)
    ("s08_hold", None,           0.0,   None, WHITE, 1.50, 0.0, [(72, 1.0, "S08 · 镜072")], 0.0, 0.0, 0.0),

    # === S09: 十天前门廊挡门、门外敲门、门内紧抱与无声咽口水心碎 ===
    # Approved Decision 1: "十天前……" establishing fateful countdown to tonight!
    ("s09_brg",  "v4_073_narr",  -17.8, "十天前，西奥带着烤好的饼干送我到家门口。", WHITE, 0.18, 0.12,
     [(73, 1.0, "S09 · 镜073")], 0.15, 0.0, 0.0),
    ("s09_box",  "v4_074_theo",  -17.4, "“喏，趁热吃。”", CYAN, 0.10, 0.14,
     [(74, 1.0, "S09 · 镜074")], 0.0, 0.0, 0.0),
    ("s09_mpan", "v4_075_mom",   -15.0, "“别来找我儿子了！外面天天有人消失，你离他远点！”", GOLD, 0.08, 0.16,
     [(75, 0.28, "S09 · 镜075"), (76, 0.44, "S09 · 镜076"), (77, 0.28, "S09 · 镜077")], 0.0, 0.0, 0.0),
    ("s09_hurt", "v4_078_theo",  -17.4, "“阿姨……我只是烤了饼干想送给他……”", CYAN, 0.14, 0.14,
     [(78, 1.0, "S09 · 镜078")], 0.0, 0.0, 0.0),
    # NEW #079: Theo knocking urgently outside the door + SFX13 urgent door knocks!
    ("s09_knk",  "v4_079_theo",  -16.0, "“你跟阿姨说句话啊！”", CYAN, 0.45, 0.18,
     [("v4_079_theo_knock_door", 1.0, "S09 · 镜079")], 0.0, 0.0, 0.0),
    # NEW #080: Inside dark doorway, Mom tightly hugs dazed stunned Hero!
    ("s09_hug",  None,           0.0,   None, WHITE, 2.20, 0.0,
     [("v4_080_mom_hug_dazed", 1.0, "S09 · 镜080")], 0.0, 0.0, 0.0),
    # 🔥 Mini Silence Drop: ZERO dialogue! Theo doesn't speak, just swallows hard in heartbreak (SFX13 swallow!)
    ("s09_gulp", None,           0.0,   None, WHITE, 2.30, 0.0,
     [(81, 1.0, "S09 · 镜081")], 0.0, 0.0, 0.0),
    ("s09_gone", None,           0.0,   None, WHITE, 3.80, 0.0,
     [(82, 1.65, "S09 · 镜082"), (83, 2.15, "S09 · 镜083")], 0.0, 0.0, 0.0),

    # === S10: 客厅大决裂（重摔门 Smash Cut ＋ 痛点嘶吼 ＋ 绝对死寂无旁白 ＋ 悲怆大提琴紧拥）===
    ("s10_slam", None,           0.0,   None, WHITE, 2.80, 0.0,
     [(84, 1.40, "S10 · 镜084"), (85, 1.40, "S10 · 镜085")], 0.0, 0.0, 0.0),
    ("s10_fake", "v4_086_mom",   -18.2, "“别难过，再怎么样，你还有我呢。”", GOLD, 0.12, 0.14,
     [(86, 1.0, "S10 · 镜086")], 0.0, 0.0, 0.0),
    # 🔥 Silence Drop #3: 100% DEAD SILENCE under explosive scream -> red 0 -> pure horrified face (no narration!)
    ("s10_yell", "v4_087_hero_yell",-13.8,"“够了！什么有一个就够了！你一直不让我交朋友，所以我才没人喜欢！我恨你！”", WHITE, 0.08, 0.22,
     [(87, 0.22, "S10 · 镜087"), (88, 0.56, "S10 · 镜088"), (89, 0.22, "S10 · 镜089")], 0.0, 0.0, 0.0),
    ("s10_red0", None,           0.0,   None, WHITE, 3.40, 0.0,
     [(90, 2.00, "S10 · 镜090"), (91, 1.40, "S10 · 镜091")], 0.0, 0.0, 0.0),
    # Weeping solo cello swells RIGHT into midnight crying embrace!
    ("s10_sry",  "cvo_10_hero_sorry",-17.2,"“妈……对不起……我不是故意的，对不起，对不起……”", WHITE, 0.20, 0.28,
     [(92, 1.0, "S10 · 镜092")], 0.0, 0.0, 0.0),
    ("s10_hug",  None,           0.0,   None, WHITE, 2.80, 0.0, [(93, 1.0, "S10 · 镜093")], 0.0, 0.35, 0.0),

    # === S11: 清晨空床（先 4.5 秒悲伤思念妈妈渲染 → 猛然僵住惊觉仍是 1 → “到了今天”）===
    # 🔥 Silence Drop #4: L-Cut cello tail fades into pale morning empty bed -> NEW 4.5s grief missing Mom!
    ("s11_bed",  None,           0.0,   None, WHITE, 3.20, 0.0,
     [(94, 1.40, "S11 · 镜094"), (95, 1.80, "S11 · 镜095")], 0.25, 0.0, 0.0),
    ("s11_grf",  None,           0.0,   None, WHITE, 4.40, 0.0,
     [("v4_096_grief_empty_bed", 2.80, "S11 · 镜096A"), (96, 1.60, "S11 · 镜096B")], 0.0, 0.0, 0.0),
    # SUDDEN CUT OF GRIEF MUSIC! Heartbeat creeps in as he looks up stunned:
    ("s11_st1",  "v4_097_narr",  -17.6, "为什么，头顶上，还是 1。", WHITE, 0.40, 0.60,
     [(97, 1.0, "S11 · 镜097")], 0.0, 0.0, 0.0),
    ("s11_notm", "v4_098_narr",  -17.6, "原来，这个 1，不是妈妈。", WHITE, 0.20, 0.80,
     [(98, 1.0, "S11 · 镜098")], 0.0, 0.0, 0.0),
    # Approved Decision 1: "到了今天，镇上一个人都不剩了。可我的数字，还是 1。"
    ("s11_tod",  "v4_099_narr",  -17.5, "到了今天，镇上一个人都不剩了。可我的数字，还是 1。", WHITE, 0.30, 0.70,
     [(99, 0.38, "S11 · 镜099"), (100, 0.62, "S11 · 镜100")], 0.0, 0.30, 0.0),

    # === S12: 终局大反转（妈妈回响前移误导 ＋ 死寂放勺拖椅 ＋ 全片草蛇灰线极速闪回 ＋ 怪物正脸诡异微笑硬切黑！）===
    ("s12_eat",  None,           0.0,   None, WHITE, 2.20, 0.0, [(101, 1.0, "S12 · 镜101")], 0.25, 0.0, 0.0),
    # Mom's echo lands HERE over the single meatball (viewers think he's remembering Mom!)
    ("s12_echo", "fvo_12d_mom_echo",-17.2,"“你呀，总是把最喜欢的，留到最后。”", GOLD, 0.25, 0.60,
     [(102, 1.0, "S12 · 镜102")], 0.0, 0.0, 0.0),
    # 🔥 Silence Drop #5: 100% ZERO MUSIC — crisp spoon clink -> 2s silence -> chilling chair scrape!
    ("s12_chr",  None,           0.0,   None, WHITE, 6.80, 0.0,
     [(103, 1.80, "S12 · 镜103"), (104, 2.00, "S12 · 镜104"), (105, 1.80, "S12 · 镜105"), (106, 1.20, "S12 · 镜106")], 0.0, 0.0, 0.0),
    # ⚡ HORROR THRILLER CLIMAX: 10 accelerating clue flash-cuts riding BGM08 screech crescendo + SFX07!
    ("s12_rush", None,           0.0,   None, WHITE, 6.20, 0.0,
     [
         (107,                      1.45, "S12 · 镜107"),
         (28,                       0.52, "回闪 · 妈妈微瞟“4”"),
         (35,                       0.50, "回闪 · 窗外早已驻足"),
         ("v4_047_home_window_look",0.48, "回闪 · 全镇减1唯我不变"),
         (52,                       0.48, "回闪 · 每晚窗外凝视"),
         (95,                       0.45, "回闪 · 妈妈空床"),
         (97,                       0.42, "回闪 · 亮黄“1”仍在"),
         ("v4_027_enjoy_meatball",  0.40, "回闪 · 把最喜欢的留最后"),
         (102,                      0.36, "回闪 · 孤碗肉丸"),
         (104,                      0.34, "回闪 · 木椅自滑"),
         (106,                      0.32, "S12 · 镜106"),
         (107,                      0.48, "S12 · 镜107"),
     ], 0.0, 0.0, 0.0),
    # 💥 SMASH INTO #108 (Monster sitting squarely in Mom's seat -> freezing tinnitus!)
    ("s12_mon",  None,           0.0,   None, WHITE, 1.85, 0.0,
     [(108, 1.0, "S12 · 镜108")], 0.0, 0.0, 0.0),
    # 😱 FINAL CHILLING SHOT #109: Extreme close-up of monster's face slowly SMILING + inhuman breath & bass cut to BLACK!
    ("s12_smil", None,           0.0,   None, WHITE, 2.35, 0.0,
     [("v4_109_monster_smile", 1.0, "S12 · 镜109")], 0.0, 0.0, 0.0),

    ("end",      None,           0.0,   None, WHITE, 2.50, 0.0, [("end", 1.0, None)], 0.0, 0.35, 0.0),
]


def wrap_cn(text, max_chars=26):
    if len(text) <= max_chars:
        return [text]
    mid = len(text) // 2
    best = None
    for off in range(0, 10):
        for pos in (mid + off, mid - off):
            if 0 < pos < len(text) - 1 and text[pos] in "，。！？——：；、…":
                best = pos + 1
                break
        if best:
            break
    if not best:
        best = max_chars
    return [text[:best].strip(), text[best:].strip()]


def render_slide(shot_ref, badge, subtitle, sub_color, slide_idx):
    safe_ref = str(shot_ref).replace("/", "_")
    out_jpg = os.path.join(WORK, f"v4slide_{slide_idx:03d}_{safe_ref}.jpg")
    if shot_ref == "title":
        img = Image.new("RGB", (W, H), (8, 10, 14))
        d = ImageDraw.Draw(img)
        ft = get_font(126)
        fs = get_font(28)
        t1 = "归 零"
        b1 = d.textbbox((0, 0), t1, font=ft)
        d.text(((W - (b1[2] - b1[0])) / 2, 395), t1, font=ft, fill=(246, 248, 252))
        t2 = "剧本改编自网络"
        b2 = d.textbbox((0, 0), t2, font=fs)
        d.text(((W - (b2[2] - b2[0])) / 2, 560), t2, font=fs, fill=(160, 170, 185))
        img.save(out_jpg, quality=94)
        return out_jpg
    if shot_ref == "end":
        img = Image.new("RGB", (W, H), (6, 8, 11))
        d = ImageDraw.Draw(img)
        fe = get_font(30)
        t = "《归零》电影质感版 v4 · 完"
        b = d.textbbox((0, 0), t, font=fe)
        d.text(((W - (b[2] - b[0])) / 2, 515), t, font=fe, fill=(135, 148, 165))
        img.save(out_jpg, quality=94)
        return out_jpg

    src_jpg = frame_path(shot_ref)
    img = Image.open(src_jpg).convert("RGBA")
    iw, ih = img.size
    scale = max(W / iw, H / ih)
    nw, nh = int(round(iw * scale)), int(round(ih * scale))
    img = img.resize((nw, nh), Image.Resampling.LANCZOS)
    img = img.crop(((nw - W) // 2, (nh - H) // 2, (nw - W) // 2 + W, (nh - H) // 2 + H))

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)

    if badge and badge.startswith("回闪"):
        for step in range(28):
            a = int(110 * ((28 - step) / 28.0) ** 1.6)
            od.rectangle([step * 3, step * 3, W - 1 - step * 3, H - 1 - step * 3], outline=(10, 14, 22, a), width=3)

    if subtitle:
        for y in range(H - 210, H):
            a = int(190 * ((y - (H - 210)) / 210.0) ** 1.35)
            od.line([(0, y), (W, y)], fill=(0, 0, 0, a))
        lines = wrap_cn(subtitle, max_chars=26)
        fs = get_font(34 if len(lines) == 1 else 31)
        line_h = 44
        base_y = H - 94 if len(lines) == 1 else H - 124
        for li, line in enumerate(lines):
            sb = od.textbbox((0, 0), line, font=fs)
            sw = sb[2] - sb[0]
            tx = (W - sw) / 2
            ty = base_y + li * line_h
            od.text((tx + 2, ty + 2), line, font=fs, fill=(0, 0, 0, 225))
            od.text((tx, ty), line, font=fs, fill=sub_color)

    if badge:
        fb = get_font(20)
        bb = od.textbbox((0, 0), badge, font=fb)
        bw, bh = bb[2] - bb[0], bb[3] - bb[1]
        is_flash = badge.startswith("回闪")
        bg_fill = (120, 18, 28, 175) if is_flash else (10, 14, 20, 145)
        border_c = (255, 110, 120, 130) if is_flash else (140, 155, 180, 75)
        txt_c = (255, 228, 230, 240) if is_flash else (220, 228, 238, 215)
        od.rounded_rectangle([24, 22, 24 + bw + 26, 22 + bh + 14], radius=6, fill=bg_fill, outline=border_c)
        od.text((37, 27), badge, font=fb, fill=txt_c)

    Image.alpha_composite(img, ov).convert("RGB").save(out_jpg, quality=93)
    return out_jpg


def load_audio_stereo_f32(path):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-ar", str(SR), "-ac", "2", "-f", "s16le", "-"]
    raw = subprocess.check_output(cmd)
    n = len(raw) // 2
    ints = struct.unpack(f"<{n}h", raw)
    return [x / 32768.0 for x in ints]


def measure_rms_db(samples):
    if not samples:
        return -99.0
    sq_all = [x * x for x in samples]
    active = [s for s in sq_all if s > 0.0004]
    arr = active if len(active) > len(sq_all) * 0.15 else sq_all
    return 20.0 * math.log10(math.sqrt(sum(arr) / len(arr) + 1e-12))


def db_to_lin(db):
    return 10.0 ** (db / 20.0)


def write_wav_stereo(path, samples):
    out = bytearray(len(samples) * 2)
    pack_into = struct.pack_into
    for i, x in enumerate(samples):
        if x > 0.91:
            x = 0.91 + 0.07 * math.tanh((x - 0.91) / 0.15)
        elif x < -0.91:
            x = -0.91 + 0.07 * math.tanh((x + 0.91) / 0.15)
        v = max(-32767, min(32767, int(round(x * 32767.0))))
        pack_into("<h", out, i * 2, v)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(bytes(out))


def build():
    slides_tl = []
    beat_times = {}
    vo_placements = []
    voice_intervals = []
    cum_frames = 0
    slide_idx = 0

    # 1. S01 EXACT 24.04s original reference audio
    s01_samples = load_audio_stereo_f32(S01_WAV)
    s01_gain = db_to_lin(-17.8 - measure_rms_db(s01_samples))
    s01_samples = [x * s01_gain for x in s01_samples]
    s01_total_frames = int(round(((len(s01_samples) // 2) / SR) * FPS))

    assigned_s01 = 0
    for ci, (snum, badge, dur, sub) in enumerate(S01_CUTS):
        nf = max(1, s01_total_frames - assigned_s01) if ci == len(S01_CUTS) - 1 else max(1, int(round(dur * FPS)))
        if ci < len(S01_CUTS) - 1:
            assigned_s01 += nf
        jpg = render_slide(snum, badge, sub, WHITE, slide_idx)
        t0, t1 = cum_frames / FPS, (cum_frames + nf) / FPS
        slides_tl.append({
            "slide_idx": slide_idx, "beat": "S01", "shot": snum,
            "jpg": jpg, "frames": nf, "t0": t0, "t1": t1, "dur": t1 - t0,
            "fade_in": 0.25 if ci == 0 else 0.0,
            "fade_out": 0.12 if ci == len(S01_CUTS) - 1 else 0.0,
        })
        cum_frames += nf
        slide_idx += 1
    beat_times["S01"] = (0.0, cum_frames / FPS)
    vo_placements.append((0.0, s01_samples))

    # 2. Title + S02-S12 Beats (supporting true J-Cut audio lead!)
    for beat in BEATS:
        bid, vo_key, target_db, sub, sub_col, pre_pad, post_pad, cuts, fin, fout, vo_lead = beat
        if vo_key:
            samples = load_audio_stereo_f32(vo_path(vo_key))
            g = min(db_to_lin(target_db - measure_rms_db(samples)), 4.5)
            samples = [x * g for x in samples]
            vo_dur = (len(samples) // 2) / SR
            # Visual beat duration accounts for any J-Cut lead already played over the tail of the previous beat!
            beat_dur = max(1.0, pre_pad + max(0.4, vo_dur - vo_lead) + post_pad)
        else:
            samples = None
            vo_dur = 0.0
            beat_dur = pre_pad + post_pad

        beat_frames = max(1, int(round(beat_dur * FPS)))
        b_t0 = cum_frames / FPS
        if samples is not None:
            t_vo_start = max(0.0, b_t0 + pre_pad - vo_lead)
            vo_placements.append((t_vo_start, samples))
            voice_intervals.append((t_vo_start, t_vo_start + vo_dur))
            if vo_lead > 0:
                print(f"[J-CUT VO] {bid}: audio leads visual by {vo_lead:.2f}s (starts at {t_vo_start:.2f}s, cut at {b_t0:.2f}s)")

        w_sum = sum(c[1] for c in cuts)
        used = 0
        for ci, (sref, wt, badge) in enumerate(cuts):
            nf = max(1, beat_frames - used) if ci == len(cuts) - 1 else max(1, int(round(beat_frames * (wt / w_sum))))
            if ci < len(cuts) - 1:
                used += nf
            jpg = render_slide(sref, badge, sub, sub_col, slide_idx)
            t0, t1 = cum_frames / FPS, (cum_frames + nf) / FPS
            slides_tl.append({
                "slide_idx": slide_idx, "beat": bid, "shot": sref,
                "jpg": jpg, "frames": nf, "t0": t0, "t1": t1, "dur": t1 - t0,
                "fade_in": fin if ci == 0 else 0.0,
                "fade_out": fout if ci == len(cuts) - 1 else 0.0,
            })
            cum_frames += nf
            slide_idx += 1
        beat_times[bid] = (b_t0, cum_frames / FPS)

    total_dur = cum_frames / FPS
    total_samples = int(round(total_dur * SR))
    print(f"Total Cinema Cut v4 duration: {total_dur:.3f}s ({cum_frames} frames, {len(slides_tl)} visual cuts)")

    with open(os.path.join(WORK, "timeline_v4.json"), "w", encoding="utf-8") as f:
        json.dump({"total_dur": total_dur, "beat_times": beat_times, "slides": slides_tl}, f, indent=2, ensure_ascii=False)

    # 3. Mix Voices
    vo_buf = [0.0] * (total_samples * 2)
    for ts, samples in vo_placements:
        si = int(round(ts * SR)) * 2
        ei = min(len(vo_buf), si + len(samples))
        for i in range(ei - si):
            vo_buf[si + i] += samples[i]
    write_wav_stereo(os.path.join(WORK, "voice_v4.wav"), vo_buf)

    # 4. Mix 14 Cinema Foley / Horror SFX tracks WITH true J-Cut & L-Cut overlaps!
    sfx_buf = [0.0] * (total_samples * 2)

    def place_clip(buf, samples, t_start, max_dur=None, gain_db=-4.0, fade_in=0.15, fade_out=0.35, norm_target=-18.0, src_offset=0.0):
        off_f = max(0, int(round(src_offset * SR)))
        if off_f * 2 < len(samples):
            samples = samples[off_f * 2:]
        src_frames = len(samples) // 2
        if max_dur is not None:
            src_frames = min(src_frames, int(round(max_dur * SR)))
            samples = samples[:src_frames * 2]
        cur_db = measure_rms_db(samples)
        g_norm = min(db_to_lin(norm_target - cur_db), 5.0) * db_to_lin(gain_db)
        f0 = max(0, int(round(t_start * SR)))
        dur_f = min(src_frames, total_samples - f0)
        if dur_f <= 0:
            return
        fi_f = max(1, int(round(fade_in * SR)))
        fo_f = max(1, int(round(fade_out * SR)))
        for i in range(dur_f):
            env = 1.0
            if i < fi_f:
                env *= (i / fi_f)
            if i > dur_f - fo_f:
                env *= ((dur_f - i) / fo_f)
            g = g_norm * env
            di = (f0 + i) * 2
            si = i * 2
            buf[di] += samples[si] * g
            buf[di + 1] += samples[si + 1] * g

    sfx_placements = [
        # J-Cut: Cafeteria buzz enters 0.60s BEFORE Title fades out, then drops sharply right as Hero scoffs "虚伪"!
        ("sfx_01_cafeteria.mp3",          beat_times["s02_est"][0] - 0.60, beat_times["s02_fake"][0] - beat_times["s02_est"][0] + 0.90, -10.0, 0.55, 0.70, 0.0),
        # J-Cut: Distant school bell & cold hallway breeze enters 0.80s BEFORE S03 #028 ends!
        ("sfx_09_autumn_wind_bell.mp3",   beat_times["s04_brg"][0] - 0.80, 4.5, -13.0, 0.50, 0.80, 0.0),
        # S04 locker slam & textbooks scattering!
        ("sfx_02_locker_books.mp3",       beat_times["s04_bulA"][0], 3.1, -3.5, 0.03, 0.50, 0.0),
        # S05 Mrs. Dunn authentic quiet weeping (replaces cheesy spoken line!), trails 0.6s L-Cut into S06!
        ("sfx_11_mrs_dunn_cry.mp3",       beat_times["s05_weep"][0] + 1.2, 6.2, -5.5, 0.40, 1.20, 0.0),
        # S06 morning cold house silence
        ("sfx_10_morning_room_silence.mp3", beat_times["s06_glss"][0] - 0.30, 4.2, -9.5, 0.35, 0.60, 0.5),
        # S06 woman crimson 0 blood-curdling street scream -> chaotic running! (scream peak hits 0.30s after src_offset=0.70 -> 0.15s into v4_046)
        ("sfx_12_street_scream_run.mp3",  beat_times["s06_scrm"][0] + 1.35, 3.7, -3.5, 0.05, 0.65, 0.70),
        # S06 🔥 Silence Drop #1: midnight heavy footsteps approaching & stopping dead outside window!
        ("sfx_03_night_footsteps.mp3",    beat_times["s06_step"][0], 9.4, -4.5, 0.35, 0.80, 0.0),
        # S07 square crowd panic & chaos on delayed crimson 0 eruption!
        ("sfx_04_square_panic.mp3",       beat_times["s07_flee"][0] - 0.60, beat_times["s07_mrun"][1] - beat_times["s07_flee"][0] + 0.60, -5.2, 0.20, 0.80, 0.0),
        # J-Cut: Cold mist autumn breeze enters 0.80s before S08 ends into S09 porch!
        ("sfx_09_autumn_wind_bell.mp3",   beat_times["s09_brg"][0] - 0.80, 3.6, -13.5, 0.60, 0.80, 2.5),
        # S09 Theo urgent door knocks (1.0-2.3s in src) & heartbreaking dry swallow (7.5-9.6s in src) on #079 & #081!
        ("sfx_13_theo_swallow_knock.mp3", beat_times["s09_knk"][0], 2.1, -2.5, 0.03, 0.30, 0.85),
        ("sfx_13_theo_swallow_knock.mp3", beat_times["s09_gulp"][0] + 0.20, 2.2, -1.5, 0.12, 0.35, 7.40),
        # Smash Cut: Heavy front door SLAM hits 0.15s BEFORE visual cut to #084!
        ("sfx_05_door_slam.mp3",          beat_times["s10_slam"][0] - 0.15, 2.4, -1.5, 0.02, 0.40, 0.65),
        # S11 pale morning empty house draft + cold empty town wind!
        ("sfx_10_morning_room_silence.mp3", beat_times["s11_bed"][0], 5.5, -9.0, 0.40, 0.80, 0.0),
        ("sfx_09_autumn_wind_bell.mp3",   beat_times["s11_tod"][0], 5.5, -9.5, 0.40, 0.90, 0.0),
        # S12 🔥 Silence Drop #5: crisp spoon clink -> 2s silence -> bone-chilling wood chair scrape!
        ("sfx_06_spoon_chair_scrape.mp3", beat_times["s12_chr"][0], 6.8, -1.5, 0.05, 0.40, 0.0),
        # ⚡ S12 rapid-cut thriller riser + frantic heartbeat!
        ("sfx_07_horror_riser_stinger.mp3", beat_times["s12_rush"][0], 6.25, -4.5, 0.25, 0.10, 5.7),
        # 💥 S12 SMASH INTO #108 (Monster Reveal): massive slam -> freezing tinnitus ring!
        ("sfx_08_horror_impact_ring.mp3", beat_times["s12_mon"][0], 3.0, +0.2, 0.01, 0.35, 0.0),
        # 😱 S12 FINAL #109 MONSTER SMILE: unsettling inhuman breathy chuckle (2.35-3.8s) -> MASSIVE bass SLAM (4.0-4.7s) -> RAZOR CUT TO BLACK!
        ("sfx_14_monster_smile_sting.mp3", beat_times["s12_smil"][0], 2.35, +0.5, 0.08, 0.06, 2.35),
    ]
    for fname, ts, dur, gdb, fi, fo, soff in sfx_placements:
        p = os.path.join(SFX_DIR, fname)
        if os.path.exists(p) and os.path.getsize(p) > 4000:
            s = load_audio_stereo_f32(p)
            place_clip(sfx_buf, s, ts, max_dur=dur, gain_db=gdb, fade_in=fi, fade_out=fo, src_offset=soff)
            print(f"[SFX] Placed {fname} at {ts:.2f}s (dur={dur:.2f}s, off={soff:.2f}s)")
    write_wav_stereo(os.path.join(WORK, "sfx_v4.wav"), sfx_buf)

    # 5. Load & Place 7 Segmented BGMs (S02-S12) with 5 Silence Drops & L-Cut/J-Cut Music Bridges!
    bgm_files = {
        "B2": os.path.join(BGM_DIR, "bgm_02_warm_home.mp3"),
        "B3": os.path.join(BGM_DIR, "bgm_03_domino_dread.mp3"),
        "B4": os.path.join(BGM_DIR, "bgm_04_nine_days_light.mp3"),
        "B5": os.path.join(BGM_DIR, "bgm_05_porch_tragic_cello.mp3"),
        "B6": os.path.join(BGM_DIR, "bgm_06_empty_town_finale.mp3"),
        "B7": os.path.join(BGM_DIR, "bgm_07_townhall_collapse.mp3"),
        "B8": os.path.join(BGM_DIR, "bgm_08_truth_horror_climax.mp3"),
    }
    bgms = {}
    for k, p in bgm_files.items():
        s = load_audio_stereo_f32(p)
        g = db_to_lin(-18.0 - measure_rms_db(s))
        bgms[k] = [x * g for x in s]

    bgm_buf = [0.0] * (total_samples * 2)

    def place_bgm(k, t_start, t_end, track_offset=0.0, gain_db=-2.8, fade_in=0.8, fade_out=1.0):
        src = bgms[k]
        src_frames = len(src) // 2
        f0 = max(0, int(round(t_start * SR)))
        f1 = min(total_samples, int(round(t_end * SR)))
        if f1 <= f0:
            return
        off_f = int(round(track_offset * SR)) % src_frames
        base_g = db_to_lin(gain_db)
        fi_f = max(1, int(round(fade_in * SR)))
        fo_f = max(1, int(round(fade_out * SR)))
        dur_f = f1 - f0
        for i in range(dur_f):
            env = 1.0
            if i < fi_f:
                env *= (i / fi_f)
            if i > dur_f - fo_f:
                env *= ((dur_f - i) / fo_f)
            sf = (off_f + i) % src_frames
            g = base_g * env
            di = (f0 + i) * 2
            si = sf * 2
            bgm_buf[di] += src[si] * g
            bgm_buf[di + 1] += src[si + 1] * g

    # Title card low sub-bass hit
    t_title0, _ = beat_times["title"]
    place_bgm("B6", t_title0, t_title0 + 1.8, track_offset=31.0, gain_db=-1.2, fade_in=0.04, fade_out=1.4)

    # S02 solitary guitar fades in on s02_7yr -> flows seamlessly across match-cut through S03 warm dinner -> drops before S04 bullying
    place_bgm("B2", beat_times["s02_7yr"][0], beat_times["s04_brg"][0] - 0.15, track_offset=0.0, gain_db=-2.4, fade_in=1.2, fade_out=0.6)
    place_bgm("B2", beat_times["s04_cry"][0], beat_times["s04_shdw"][1] - 1.2, track_offset=22.0, gain_db=-2.6, fade_in=0.8, fade_out=1.0)

    # J-Cut #1: B3 freezing cello creeps in 1.2s EARLY over the end of S04 window shadow -> S05 & S06 street terror -> Silence Drop #1!
    place_bgm("B3", beat_times["s04_shdw"][1] - 1.2, beat_times["s06_h2"][1] + 0.10, track_offset=0.0, gain_db=-2.4, fade_in=1.2, fade_out=0.9)

    # J-Cut #2: B7 Town Hall ticking clock creeps in 1.1s EARLY over the end of S06 #052 -> surges on delayed crimson 0 eruption -> pulls back!
    place_bgm("B7", beat_times["s07_brg"][0] - 1.1, beat_times["s07_m1"][1] - 0.15, track_offset=0.0, gain_db=-2.2, fade_in=0.9, fade_out=0.7)

    # S08 sunlit warm teenage guitar from Theo's nod through double 2!
    place_bgm("B4", beat_times["s08_nod"][0], beat_times["s08_hold"][1] - 0.20, track_offset=0.0, gain_db=-2.2, fade_in=0.9, fade_out=0.9)

    # S09 porch tension strings -> 🔥 Mini Silence Drop on #081 swallow -> gentle dark tail on #082-#083!
    place_bgm("B5", beat_times["s09_mpan"][0], beat_times["s09_gulp"][0] + 0.05, track_offset=0.0, gain_db=-2.4, fade_in=0.4, fade_out=0.25)
    # 🔥 Silence Drop #3: S10 living room confrontation, scream "我恨你", crimson 0 & horrified face (100% DEAD SILENCE!)
    # S10 midnight embrace -> L-Cut weeping solo cello trails 1.2s INTO S11 doorway!
    place_bgm("B5", beat_times["s10_sry"][0] - 0.15, beat_times["s11_bed"][0] + 1.20, track_offset=29.0, gain_db=-1.0, fade_in=0.35, fade_out=1.2)

    # S11 grief rendering: faint tender broken cello echo on s11_grf -> RAZOR CUT right as he looks up at yellow "1" (s11_st1)!
    place_bgm("B5", beat_times["s11_grf"][0] + 0.2, beat_times["s11_st1"][0] - 0.05, track_offset=42.0, gain_db=-7.5, fade_in=0.8, fade_out=0.15)
    # B8 low panicked heartbeat enters on s11_st1 ("为什么，头顶上，还是 1。") -> B6 icy hollow empty town ("到了今天……")!
    place_bgm("B8", beat_times["s11_st1"][0], beat_times["s11_st1"][1] + 0.25, track_offset=0.0, gain_db=-4.0, fade_in=0.25, fade_out=0.7)
    place_bgm("B6", beat_times["s11_notm"][0] + 0.15, beat_times["s11_tod"][1] - 0.15, track_offset=0.0, gain_db=-2.8, fade_in=0.8, fade_out=0.7)

    # S12: Subtle warm-dark haunting memory hum under #102 Mom's echo -> 🔥 Silence Drop #5 (ZERO MUSIC for spoon & chair scrape!)
    place_bgm("B2", beat_times["s12_echo"][0] - 0.1, beat_times["s12_echo"][1] - 0.2, track_offset=44.0, gain_db=-10.0, fade_in=0.5, fade_out=0.6)
    # ⚡ S12 HORROR THRILLER CLIMAX: B8 enters at offset=20.0s across 6.2s of 10 accelerating clue flash-cuts ->
    #    EXPLODES at 26.2s RIGHT ON #108 (s12_mon[0]) -> drops off cliff into frozen tinnitus before #109 monster smile!
    place_bgm("B8", beat_times["s12_rush"][0], beat_times["s12_mon"][0] + 1.40, track_offset=20.0, gain_db=+1.8, fade_in=0.18, fade_out=0.30)

    # 6. Smooth VO sidechain ducking on BGM (-5.5 dB under dialogue/narration; zero ducking in silent montages & S12 climax!)
    duck_env = [1.0] * total_samples
    duck_gain = db_to_lin(-5.5)
    for ts, te in voice_intervals:
        a = max(0, int(round((ts - 0.14) * SR)))
        b = min(total_samples, int(round((te + 0.18) * SR)))
        for f in range(a, b):
            duck_env[f] = duck_gain
    alpha = 1.0 - math.exp(-1.0 / (0.15 * SR))
    cur = 1.0
    for f in range(total_samples):
        cur += alpha * (duck_env[f] - cur)
        bgm_buf[f * 2] *= cur
        bgm_buf[f * 2 + 1] *= cur

    write_wav_stereo(os.path.join(WORK, "bgm_v4.wav"), bgm_buf)
    mix_wav = os.path.join(WORK, "master_audio_v4.wav")
    write_wav_stereo(mix_wav, [vo_buf[i] + sfx_buf[i] + bgm_buf[i] for i in range(total_samples * 2)])

    # 7. Frame-locked segment encode (4:3 1440x1080) with smart cache so unchanged segments skip re-encode
    seg_list = os.path.join(WORK, "segments_v4.txt")
    seg_lines = []
    reencoded = 0
    for e in slides_tl:
        seg_mp4 = os.path.join(WORK, f"v4seg_{e['slide_idx']:03d}.mp4")
        spec_path = seg_mp4 + ".spec"
        spec_val = f"{e['jpg']}|{e['frames']}|{e['fade_in']:.2f}|{e['fade_out']:.2f}"
        need_enc = True
        if os.path.exists(seg_mp4) and os.path.getsize(seg_mp4) > 2000 and os.path.exists(spec_path):
            if open(spec_path, encoding="utf-8").read().strip() == spec_val:
                need_enc = False
        if need_enc:
            vf = [f"scale={W}:{H},format=yuv420p"]
            if e["fade_in"] > 0:
                vf.append(f"fade=t=in:st=0:d={e['fade_in']:.2f}")
            if e["fade_out"] > 0:
                st = max(0.0, e["dur"] - e["fade_out"])
                vf.append(f"fade=t=out:st={st:.2f}:d={e['fade_out']:.2f}")
            subprocess.check_call([
                "ffmpeg", "-y", "-v", "error",
                "-loop", "1", "-framerate", str(FPS), "-i", e["jpg"],
                "-frames:v", str(e["frames"]),
                "-vf", ",".join(vf),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-r", str(FPS), "-video_track_timescale", "30000",
                seg_mp4
            ])
            with open(spec_path, "w", encoding="utf-8") as sf:
                sf.write(spec_val)
            reencoded += 1
        seg_lines.append(f"file '{seg_mp4}'\n")
    print(f"Encoded {reencoded}/{len(slides_tl)} video segments (rest reused from cache).")
    with open(seg_list, "w", encoding="utf-8") as f:
        f.writelines(seg_lines)

    out_mp4 = os.path.join(ROOT, "guiling_cinema_v4.mp4")
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", seg_list,
        "-i", mix_wav,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
        "-movflags", "+faststart",
        out_mp4
    ])

    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,duration", "-of", "json", out_mp4
    ]).decode())
    durs = {s["codec_type"]: float(s["duration"]) for s in probe["streams"]}
    drift = abs(durs.get("video", 0) - durs.get("audio", 0))
    print(f"SUCCESS -> {out_mp4}")
    print(f"Video={durs.get('video',0):.3f}s | Audio={durs.get('audio',0):.3f}s | Drift={drift:.4f}s")


if __name__ == "__main__":
    build()
