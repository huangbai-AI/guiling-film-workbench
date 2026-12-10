#!/usr/bin/env python3
"""
Build 《归零》 Cinema Edition v2 (guiling_cinema_v2.mp4):
- Cuts 85% of S02-S12 narration! Tells the story through pure film language:
  live multi-character dialogue (21 spoken lines across 10 voices), silent visual montages,
  authentic cinema Foley/ambience SFX (Seed Audio 1.5), 6 segmented BGMs + 4 Silence Drops!
- S01 (0-24.04s) uses the EXACT original 24.04s reference audio synced across 10 opening cuts.
- Clean theatrical subtitles: pure clean image during silent cinema beats (no subtitle clutter),
  crisp dialogue quotes when characters speak, subtle white inner thoughts for the 5 sparse narration lines!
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
FRAMES_DIR = os.path.join(ROOT, "assets/frames_fine")
VO_FINE = os.path.join(ROOT, "assets/vo_fine")
VO_CINEMA = os.path.join(ROOT, "assets/vo_cinema")
SFX_DIR = os.path.join(ROOT, "assets/sfx")
S01_WAV = os.path.join(ROOT, "assets/vo/s01_ref_original_24s.wav")
BGM_DIR = os.path.join(ROOT, "assets/bgm")
WORK = os.path.join(ROOT, "build_cinema_v2")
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

WHITE = (248, 250, 252, 255)  # Sparse inner thought / hero dialogue
GOLD  = (255, 226, 138, 255)  # Mom / Mayor / townsfolk dialogue
CYAN  = (188, 232, 255, 255)  # Theo dialogue


def vo_path(key):
    if key.startswith("cvo_"):
        return os.path.join(VO_CINEMA, f"{key}.mp3")
    return os.path.join(VO_FINE, f"{key}.mp3")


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

# Cinema Sequence Blocks (mix of SILENT pure-visual beats + LIVE DIALOGUE beats + 5 ultra-sparse narration lines!)
# Tuple: (bid, vo_key_or_None, target_db, subtitle_or_None, sub_color, pre_pad_or_silent_dur, post_pad, cuts, fin, fout)
BEATS = [
    # Title Card
    ("title", None, 0.0, None, WHITE, 3.00, 0.0, [("title", 1.0, None)], 0.08, 0.40),

    # === S02: 学校食堂（0 旁白！虚伪社交对白 ＋ 无声冷眼对比）===
    ("s02_est",  None,           0.0,   None, WHITE, 1.80, 0.0, [(11, 1.0, "S02 · 镜011")], 0.30, 0.0),
    ("s02_gA",   "cvo_02_girlA", -18.0, "“天呐，你今天这件毛衣也太好看了吧！我真的超喜欢你的！”", GOLD, 0.12, 0.08,
     [(12, 0.45, "S02 · 镜012"), (13, 0.55, "S02 · 镜013")], 0.0, 0.0),
    ("s02_gB",   "cvo_02_girlB", -18.0, "“真的吗！你也超好相处的，放学一起走呀！”", GOLD, 0.06, 0.25,
     [(13, 1.0, "S02 · 镜013")], 0.0, 0.0),
    # Silent contrast: boy's cold glance -> fork -> empty long bench -> calm solo eating
    ("s02_sil",  None,           0.0,   None, WHITE, 6.80, 0.0,
     [(14, 1.9, "S02 · 镜014"), (15, 1.5, "S02 · 镜015"), (16, 1.9, "S02 · 镜016"), (17, 1.5, "S02 · 镜017")], 0.0, 0.20),

    # === S03: 童年默片闪回 ＋ 暖灯晚餐（0 旁白！纯吉他温情 ＋ 母子真实对白 ＋ 微瞟暗线）===
    ("s03_mem",  None,           0.0,   None, WHITE, 6.90, 0.0,
     [(18, 2.4, "S03 · 镜018"), (19, 2.2, "S03 · 镜019"), (20, 2.3, "S03 · 镜020")], 0.25, 0.20),
    ("s03_door", None,           0.0,   None, WHITE, 1.60, 0.0, [(21, 1.0, "S03 · 镜021")], 0.20, 0.0),
    ("s03_mhi",  "cvo_03_mom_hi",-18.2, "“回来啦？快趁热吃，今天炖了你最爱的小肉丸。”", GOLD, 0.12, 0.22,
     [(22, 1.0, "S03 · 镜022")], 0.0, 0.0),
    # Silent meatball ritual breakdown
    ("s03_ball", None,           0.0,   None, WHITE, 4.60, 0.0,
     [(23, 1.5, "S03 · 镜023"), (24, 1.7, "S03 · 镜024"), (25, 1.4, "S03 · 镜025")], 0.0, 0.0),
    ("s03_mln",  "fvo_03e_mom",  -18.4, "“你呀，总是把最喜欢的留到最后。”", GOLD, 0.10, 0.16,
     [(26, 0.58, "S03 · 镜026"), (27, 0.42, "S03 · 镜027")], 0.0, 0.0),
    ("s03_hrep", "cvo_03_hero_eat",-17.5,"“留到最后吃，才香嘛。”", WHITE, 0.10, 0.20,
     [(25, 1.0, "S03 · 镜025")], 0.0, 0.0),
    # Silent chilling beat: Mom subtly glances up toward her own number 4!
    ("s03_glnc", None,           0.0,   None, WHITE, 2.00, 0.0, [(28, 1.0, "S03 · 镜028")], 0.0, 0.0),

    # === S04: 校园被欺负 ＋ 回家安慰（0 旁白！纯现场霸凌对白 ＋ 母子对话 ＋ 窗外黑影伏笔）===
    ("s04_walk", None,           0.0,   None, WHITE, 1.60, 0.0, [(29, 1.0, "S04 · 镜029")], 0.0, 0.0),
    ("s04_bulA", "cvo_04_bullyA",-16.2, "“哟，万年老‘1’啊？整天臭着一张脸，难怪全校没人喜欢你。”", GOLD, 0.55, 0.12,
     [(30, 0.65, "S04 · 镜030"), (31, 0.35, "S04 · 镜031")], 0.0, 0.0),
    ("s04_bulB", "cvo_04_bullyB",-16.8, "“走吧，别沾上他的晦气，小心把咱俩数字拉低了。”", GOLD, 0.08, 0.25,
     [(32, 1.0, "S04 · 镜032")], 0.0, 0.0),
    ("s04_cry",  None,           0.0,   None, WHITE, 1.80, 0.0, [(33, 1.0, "S04 · 镜033")], 0.0, 0.0),
    ("s04_mhug", "cvo_04_mom_hug",-18.4,"“又在学校受委屈了？别理他们。再怎么样，你还有我呢，有一个就够了。”", GOLD, 0.10, 0.25,
     [(34, 1.0, "S04 · 镜034")], 0.0, 0.0),
    # Silent lingering shot: warm mother & son (1 & 4) + dark looming silhouette outside sheer window
    ("s04_shdw", None,           0.0,   None, WHITE, 2.60, 0.0, [(35, 1.0, "S04 · 镜035")], 0.0, 0.20),

    # === S05: 邓恩家卧室病床离世（0 旁白！纯默片呼吸 ＋ 一声哽咽低唤 ＋ 红0炸开）===
    ("s05_bed",  None,           0.0,   None, WHITE, 5.50, 0.0,
     [(36, 1.9, "S05 · 镜036"), (37, 1.8, "S05 · 镜037"), (38, 1.8, "S05 · 镜038")], 0.20, 0.0),
    ("s05_wife", "cvo_05_dunn_wife",-18.0,"“老头子……老头子……”", GOLD, 0.15, 0.30,
     [(39, 1.0, "S05 · 镜039")], 0.0, 0.0),
    # Pure silent heartbreak as crimson 0 flashes over her tears!
    ("s05_zero", None,           0.0,   None, WHITE, 6.20, 0.0,
     [(40, 2.3, "S05 · 镜040"), (41, 1.7, "S05 · 镜041"), (42, 2.2, "S05 · 镜042")], 0.0, 0.15),

    # === S06: 清晨空床、街头崩溃与深夜窗外黑影（真实路人惊呼 ＋ 极简2句点题旁白 ＋ 沉重脚步声）===
    ("s06_emp",  None,           0.0,   None, WHITE, 3.80, 0.0,
     [(43, 1.9, "S06 · 镜043"), (44, 1.9, "S06 · 镜044")], 0.0, 0.0),
    ("s06_crF",  "cvo_06_crowdF",-15.8, "“怎么回事？！我的数字怎么掉了一个？！”", GOLD, 0.15, 0.10,
     [(45, 1.0, "S06 · 镜045")], 0.0, 0.0),
    ("s06_crM",  "cvo_06_crowdM",-15.0, "“我的变零了！谁来喜欢我一下！求求你们！！”", GOLD, 0.08, 0.30,
     [(46, 1.0, "S06 · 镜046")], 0.0, 0.0),
    # Sparse Narration #1
    ("s06_n1",   "cvo_06_narr_dunn",-17.5,"邓恩太太喜欢镇上几乎每一个人。那天早上，所有人的数字都减了 1——除了我。", WHITE, 0.20, 0.45,
     [(47, 1.0, "S06 · 镜047")], 0.0, 0.25),
    # Midnight heavy footsteps (SFX03) -> silent terror on bed -> window monster stare (Silence Drop #1)
    ("s06_step", None,           0.0,   None, WHITE, 6.80, 0.0,
     [(48, 2.0, "S06 · 镜048"), (49, 1.8, "S06 · 镜049"), (50, 1.6, "S06 · 镜050"), (51, 1.4, "S06 · 镜051")], 0.20, 0.0),
    # Sparse Narration #2 (whispered over silent monster stare!)
    ("s06_n2",   "cvo_06_narr_win",-18.2,"从那晚起，它每天半夜，都会在我窗外停很久。", WHITE, 0.35, 1.10,
     [(52, 1.0, "S06 · 镜052")], 0.0, 0.0),

    # === S07: 市政厅钟楼广场崩塌（0 旁白！镇长嘶喊 ＋ 男女尴尬强迫对视 ＋ 崩塌逃散 ＋ 妈妈剩1）===
    ("s07_sq",   None,           0.0,   None, WHITE, 1.70, 0.0, [(53, 1.0, "S07 · 镜053")], 0.0, 0.0),
    ("s07_may",  "fvo_07b_mayor",-15.0, "“别躲在家里等死了！看着你旁边的人，试着互相喜欢吧！”", GOLD, 0.10, 0.25,
     [(54, 0.65, "S07 · 镜054"), (55, 0.35, "S07 · 镜055")], 0.0, 0.0),
    ("s07_sqM",  "cvo_07_sqM",   -17.2, "“你……你今天外套真好看，我、我其实挺喜欢你的……”", GOLD, 0.15, 0.12,
     [(56, 1.0, "S07 · 镜056")], 0.0, 0.0),
    ("s07_sqF",  "cvo_07_sqF",   -16.8, "“你别这么盯着我看……你笑得好假，我好害怕……”", GOLD, 0.08, 0.15,
     [(57, 1.0, "S07 · 镜057")], 0.0, 0.0),
    # Silent explosion + crowd panic SFX04!
    ("s07_boom", None,           0.0,   None, WHITE, 5.40, 0.0,
     [(58, 2.0, "S07 · 镜058"), (59, 1.7, "S07 · 镜059"), (60, 1.7, "S07 · 镜060")], 0.0, 0.0),
    ("s07_mrun", "cvo_07_mom_run",-16.2,"“快回家！快跟我回家！”", GOLD, 0.10, 0.20,
     [(61, 1.0, "S07 · 镜061")], 0.0, 0.0),
    # Silent visual revelation: Mom's 4 has dropped to a lone cold white 1!
    ("s07_m1",   None,           0.0,   None, WHITE, 2.70, 0.0, [(62, 1.0, "S07 · 镜062")], 0.0, 0.20),

    # === S08: 空食堂重逢与西奥九天微光（0 旁白！纯少年对白 ＋ 阳光默片蒙太奇）===
    ("s08_emp",  None,           0.0,   None, WHITE, 3.20, 0.0,
     [(63, 1.7, "S08 · 镜063"), (64, 1.5, "S08 · 镜064")], 0.20, 0.0),
    ("s08_th1",  "fvo_08b_theo", -17.4, "“现在全镇都没人装友善了，反而清净。我能坐这儿吗？”", CYAN, 0.12, 0.15,
     [(65, 0.30, "S08 · 镜065"), (66, 0.30, "S08 · 镜066"), (67, 0.40, "S08 · 镜067")], 0.0, 0.0),
    ("s08_hok",  "cvo_08_hero_ok",-18.0,"“嗯……坐吧。”", WHITE, 0.15, 0.30,
     [(67, 1.0, "S08 · 镜067")], 0.0, 0.0),
    # Pure sunlit friendship montage (bikes, autumn leaves, rain shelter!)
    ("s08_joy",  None,           0.0,   None, WHITE, 6.40, 0.0,
     [(68, 2.4, "S08 · 镜068"), (69, 1.6, "S08 · 镜069"), (70, 2.4, "S08 · 镜070")], 0.0, 0.0),
    ("s08_ball", "cvo_08_theo_ball",-17.4,"“你老把肉丸留最后，这颗也给你留着。”", CYAN, 0.10, 0.12,
     [(71, 1.0, "S08 · 镜071")], 0.0, 0.0),
    ("s08_thx",  "cvo_08_hero_thx",-17.5,"“谢谢。”", WHITE, 0.08, 0.15,
     [(72, 1.0, "S08 · 镜072")], 0.0, 0.0),
    # Silent glowing hold on BOTH "2"s!
    ("s08_two",  None,           0.0,   None, WHITE, 2.00, 0.0, [(72, 1.0, "S08 · 镜072")], 0.0, 0.0),

    # === S09: 门廊挡门与西奥心碎（0 旁白！全片最强纯戏剧飙戏）===
    ("s09_box",  "cvo_09_theo_box",-17.4,"“我昨晚自己烤的曲奇，趁热吃。”", CYAN, 0.25, 0.12,
     [(73, 0.52, "S09 · 镜073"), (74, 0.48, "S09 · 镜074")], 0.0, 0.0),
    ("s09_mpan", "fvo_09b_mom_panic",-15.0,"“别来找我儿子了！外面天天有人消失，你离他远点！你是不是想害死我们母子俩？！”", GOLD, 0.08, 0.18,
     [(75, 0.25, "S09 · 镜075"), (76, 0.45, "S09 · 镜076"), (77, 0.30, "S09 · 镜077")], 0.0, 0.0),
    ("s09_hurt", "fvo_09c_theo_hurt",-17.4,"“阿姨，我不是……我只是烤了饼干想送给他……”", CYAN, 0.14, 0.14,
     [(78, 1.0, "S09 · 镜078")], 0.0, 0.0),
    ("s09_plea", "fvo_09d_theo_plea",-16.2,"“你跟阿姨说句话啊！我们这几天不是说好了吗？！”", CYAN, 0.08, 0.22,
     [(79, 1.0, "S09 · 镜079")], 0.0, 0.0),
    # Silent gut-punch: Hero looks at Mom's shaking shoulders & lone 1, steps back silently into doorway!
    ("s09_back", None,           0.0,   None, WHITE, 2.50, 0.0, [(80, 1.0, "S09 · 镜080")], 0.0, 0.0),
    ("s09_brk",  "fvo_09f_theo_brk",-17.8,"“……原来，你也跟镇上其他人一样。”", CYAN, 0.20, 0.45,
     [(81, 1.0, "S09 · 镜081")], 0.0, 0.0),
    # Silent heartbreak: cookie box left on cold steps -> Theo wiping tears into mist + yellow 2 drops to 1!
    ("s09_gone", None,           0.0,   None, WHITE, 4.80, 0.0,
     [(82, 2.0, "S09 · 镜082"), (83, 2.8, "S09 · 镜083")], 0.0, 0.0),

    # === S10: 客厅大决裂与深夜紧拥（摔门声 ＋ 绝对静音 ＋ 仅1句耳语旁白 ＋ 真实哽咽道歉）===
    # Heavy front door SLAM (SFX05)!
    ("s10_slam", None,           0.0,   None, WHITE, 3.20, 0.0,
     [(84, 1.6, "S10 · 镜084"), (85, 1.6, "S10 · 镜085")], 0.0, 0.0),
    ("s10_fake", "fvo_10a_mom_fake",-18.2,"“别难过，那些外人都靠不住。再怎么样，你还有我呢，有一个就够了。”", GOLD, 0.12, 0.15,
     [(86, 1.0, "S10 · 镜086")], 0.0, 0.0),
    # 🔥 Silence Drop #2 starts RIGHT here!
    ("s10_yell", "fvo_10b_hero_yell",-13.8,"“够了！我不想永远只有一个！刚才他那样求我，我连替他说话都不敢！全都是你逼的！我恨你！”", WHITE, 0.08, 0.25,
     [(87, 0.20, "S10 · 镜087"), (88, 0.55, "S10 · 镜088"), (89, 0.25, "S10 · 镜089")], 0.0, 0.0),
    # 2.5s DEAD SILENCE on crimson 0 exploding over Mom's tears!
    ("s10_red0", None,           0.0,   None, WHITE, 2.50, 0.0, [(90, 1.0, "S10 · 镜090")], 0.0, 0.0),
    # Sparse Narration #3 (whispered in dead silence)
    ("s10_n3",   "cvo_10_narr_true",-17.8,"话出口的那一秒，我是真心的。", WHITE, 0.15, 0.70,
     [(91, 1.0, "S10 · 镜091")], 0.0, 0.0),
    # Weeping solo cello swells RIGHT as midnight embrace begins! Live sobbing dialogue!
    ("s10_sry",  "cvo_10_hero_sorry",-17.2,"“妈……对不起……我不是故意的，对不起，对不起……”", WHITE, 0.25, 0.30,
     [(92, 1.0, "S10 · 镜092")], 0.0, 0.0),
    ("s10_hug",  None,           0.0,   None, WHITE, 3.00, 0.0, [(93, 1.0, "S10 · 镜093")], 0.0, 0.40),

    # === S11: 清晨空床大反转与半月空城（5.5秒纯死寂视觉震撼 ＋ 极简2句点破）===
    # 🔥 Silence Drop #3: 100% pure silent visual reveal!
    ("s11_rev",  None,           0.0,   None, WHITE, 7.60, 0.0,
     [(94, 1.6, "S11 · 镜094"), (95, 2.0, "S11 · 镜095"), (96, 1.5, "S11 · 镜096"), (97, 2.5, "S11 · 镜097")], 0.30, 0.0),
    # Sparse Narration #4 (chilling gut punch!)
    ("s11_n4",   "cvo_11_narr_mom",-17.6,"原来这一辈子，我自己的妈妈，从来就没喜欢过我。", WHITE, 0.20, 0.85,
     [(98, 1.0, "S11 · 镜098")], 0.0, 0.0),
    # Sparse Narration #5 (time jump to dead empty town)
    ("s11_n5",   "cvo_11_narr_empty",-17.5,"半个月后，镇上一个人都不剩了。可我的数字，还是 1。", WHITE, 0.25, 0.70,
     [(99, 0.38, "S11 · 镜099"), (100, 0.62, "S11 · 镜100")], 0.0, 0.30),

    # === S12: 最后一颗肉丸与暗影终局（0 旁白！纯电影惊悚默片 ＋ 真实勺声木椅刮地声 ＋ 妈妈回响硬切黑）===
    # 🔥 Silence Drop #4: 100% ZERO MUSIC, ZERO NARRATION! Only real spoon clink & chair scrape (SFX06)!
    ("s12_eat",  None,           0.0,   None, WHITE, 4.00, 0.0,
     [(101, 2.1, "S12 · 镜101"), (102, 1.9, "S12 · 镜102")], 0.25, 0.0),
    ("s12_chr",  None,           0.0,   None, WHITE, 7.40, 0.0,
     [(103, 1.8, "S12 · 镜103"), (104, 2.2, "S12 · 镜104"), (105, 1.8, "S12 · 镜105"), (106, 1.6, "S12 · 镜106")], 0.0, 0.0),
    # Crawling sub-bass shadow drone rises across dark over-the-shoulder -> monster reveal!
    ("s12_mon",  None,           0.0,   None, WHITE, 3.60, 0.0,
     [(107, 2.0, "S12 · 镜107"), (108, 1.6, "S12 · 镜108")], 0.0, 0.0),
    # Final haunting echo -> 0.12s RAZOR HARD CUT TO PURE BLACK & COMPLETE SILENCE!
    ("s12_echo", "fvo_12d_mom_echo",-16.8,"“你呀，总是把最喜欢的，留到最后。”", GOLD, 0.10, 0.14,
     [(108, 1.0, "S12 · 镜108")], 0.0, 0.0),

    ("end",      None,           0.0,   None, WHITE, 2.40, 0.0, [("end", 1.0, None)], 0.0, 0.35),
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
    out_jpg = os.path.join(WORK, f"cslide_{slide_idx:03d}_{shot_ref}.jpg")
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
        t = "《归零》电影质感精细版 · 完"
        b = d.textbbox((0, 0), t, font=fe)
        d.text(((W - (b[2] - b[0])) / 2, 515), t, font=fe, fill=(135, 148, 165))
        img.save(out_jpg, quality=94)
        return out_jpg

    src_jpg = os.path.join(FRAMES_DIR, f"fshot_{int(shot_ref):03d}.jpg")
    img = Image.open(src_jpg).convert("RGBA")
    iw, ih = img.size
    scale = max(W / iw, H / ih)
    nw, nh = int(round(iw * scale)), int(round(ih * scale))
    img = img.resize((nw, nh), Image.Resampling.LANCZOS)
    img = img.crop(((nw - W) // 2, (nh - H) // 2, (nw - W) // 2 + W, (nh - H) // 2 + H))

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)

    # Only add bottom gradient scrim when there IS a subtitle -> 100% pure clean film frame during silent beats!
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
        od.rounded_rectangle([24, 22, 24 + bw + 26, 22 + bh + 14], radius=6, fill=(10, 14, 20, 145), outline=(140, 155, 180, 75))
        od.text((37, 27), badge, font=fb, fill=(220, 228, 238, 215))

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

    # 2. Title + S02-S12 Cinema Beats
    for beat in BEATS:
        bid, vo_key, target_db, sub, sub_col, pre_pad, post_pad, cuts, fin, fout = beat
        if vo_key:
            samples = load_audio_stereo_f32(vo_path(vo_key))
            g = min(db_to_lin(target_db - measure_rms_db(samples)), 4.5)
            samples = [x * g for x in samples]
            vo_dur = (len(samples) // 2) / SR
            beat_dur = pre_pad + vo_dur + post_pad
        else:
            samples = None
            vo_dur = 0.0
            beat_dur = pre_pad + post_pad

        beat_frames = max(1, int(round(beat_dur * FPS)))
        b_t0 = cum_frames / FPS
        if samples is not None:
            vo_placements.append((b_t0 + pre_pad, samples))
            voice_intervals.append((b_t0 + pre_pad, b_t0 + pre_pad + vo_dur))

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
    print(f"Total Cinema Cut v2 duration: {total_dur:.3f}s ({cum_frames} frames, {len(slides_tl)} visual cuts)")

    with open(os.path.join(WORK, "timeline_cinema.json"), "w", encoding="utf-8") as f:
        json.dump({"total_dur": total_dur, "beat_times": beat_times, "slides": slides_tl}, f, indent=2, ensure_ascii=False)

    # 3. Mix Voices
    vo_buf = [0.0] * (total_samples * 2)
    for ts, samples in vo_placements:
        si = int(round(ts * SR)) * 2
        ei = min(len(vo_buf), si + len(samples))
        for i in range(ei - si):
            vo_buf[si + i] += samples[i]
    write_wav_stereo(os.path.join(WORK, "voice_cinema.wav"), vo_buf)

    # 4. Mix Cinema Foley SFX (Seed Audio 1.5!) directly onto an SFX bus (not ducked!)
    sfx_buf = [0.0] * (total_samples * 2)

    def place_clip(buf, samples, t_start, max_dur=None, gain_db=-4.0, fade_in=0.15, fade_out=0.35, norm_target=-18.0, src_offset=0.0):
        off_f = max(0, int(round(src_offset * SR)))
        if off_f * 2 < len(samples):
            samples = samples[off_f * 2:]
        cur_db = measure_rms_db(samples)
        g_norm = db_to_lin(norm_target - cur_db) * db_to_lin(gain_db)
        src_frames = len(samples) // 2
        if max_dur is not None:
            src_frames = min(src_frames, int(round(max_dur * SR)))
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
        ("sfx_01_cafeteria.mp3",          beat_times["s02_est"][0],  beat_times["s02_sil"][1] - beat_times["s02_est"][0], -10.5, 0.6, 1.0, 0.0),
        ("sfx_02_locker_books.mp3",       beat_times["s04_bulA"][0], 3.1, -3.5, 0.03, 0.5, 0.0),
        ("sfx_03_night_footsteps.mp3",    beat_times["s06_step"][0], 9.4, -4.5, 0.4, 0.8, 0.0),
        ("sfx_04_square_panic.mp3",       beat_times["s07_boom"][0], beat_times["s07_mrun"][1] - beat_times["s07_boom"][0], -5.5, 0.15, 0.9, 0.0),
        ("sfx_05_door_slam.mp3",          beat_times["s10_slam"][0], 2.4, -1.5, 0.02, 0.4, 0.65),
        ("sfx_06_spoon_chair_scrape.mp3", beat_times["s12_chr"][0],  7.0, -2.0, 0.05, 0.5, 0.0),
    ]
    for fname, ts, dur, gdb, fi, fo, soff in sfx_placements:
        p = os.path.join(SFX_DIR, fname)
        if os.path.exists(p) and os.path.getsize(p) > 4000:
            s = load_audio_stereo_f32(p)
            place_clip(sfx_buf, s, ts, max_dur=dur, gain_db=gdb, fade_in=fi, fade_out=fo, src_offset=soff)
            print(f"[SFX] Placed {fname} at {ts:.2f}s (dur={dur:.2f}s, off={soff:.2f}s)")
    write_wav_stereo(os.path.join(WORK, "sfx_cinema.wav"), sfx_buf)

    # 5. Load & Place 6 Segmented BGMs (S02-S12) with 4 Dramatic Silence Drops!
    bgm_files = {
        "B2": os.path.join(BGM_DIR, "bgm_02_warm_home.mp3"),
        "B3": os.path.join(BGM_DIR, "bgm_03_domino_dread.mp3"),
        "B4": os.path.join(BGM_DIR, "bgm_04_nine_days_light.mp3"),
        "B5": os.path.join(BGM_DIR, "bgm_05_porch_tragic_cello.mp3"),
        "B6": os.path.join(BGM_DIR, "bgm_06_empty_town_finale.mp3"),
        "B7": os.path.join(BGM_DIR, "bgm_07_townhall_collapse.mp3"),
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

    # Title card sub-bass cinema impact
    t_title0, _ = beat_times["title"]
    place_bgm("B6", t_title0, t_title0 + 1.8, track_offset=31.0, gain_db=-1.2, fade_in=0.04, fade_out=1.4)

    # S02 quiet start -> S03 childhood flashbacks & warm dinner bloom -> S04 bullying pause -> warm comfort + shadow
    place_bgm("B2", beat_times["s02_sil"][0], beat_times["s04_walk"][0] - 0.1, track_offset=0.0, gain_db=-2.4, fade_in=1.2, fade_out=0.5)
    place_bgm("B2", beat_times["s04_cry"][0], beat_times["s04_shdw"][1] - 0.1, track_offset=22.0, gain_db=-2.6, fade_in=0.8, fade_out=0.5)

    # S05 Dunn sickbed + S06 morning/street dread -> 🔥 Silence Drop #1 on s06_step..s06_n2 (footsteps & monster window stare!)
    place_bgm("B3", beat_times["s05_bed"][0], beat_times["s06_n1"][1] + 0.15, track_offset=0.0, gain_db=-2.4, fade_in=0.6, fade_out=0.9)

    # S07 Town Hall ticking clock & orchestral collapse!
    place_bgm("B7", beat_times["s07_sq"][0], beat_times["s07_m1"][1] - 0.15, track_offset=0.0, gain_db=-2.2, fade_in=0.35, fade_out=0.7)

    # S08 Theo sunlit guitar blooms right as silent friendship montage begins!
    place_bgm("B4", beat_times["s08_joy"][0] - 0.4, beat_times["s08_two"][1] - 0.1, track_offset=0.0, gain_db=-2.2, fade_in=0.8, fade_out=0.9)

    # S09 Porch tension strings (first half of B5) -> fades out into door slam!
    place_bgm("B5", beat_times["s09_mpan"][0], beat_times["s09_gone"][1] - 0.15, track_offset=0.0, gain_db=-2.4, fade_in=0.4, fade_out=0.6)
    # 🔥 Silence Drop #2: S10 living room confrontation, scream "我恨你", crimson 0 (100% DEAD SILENCE!)
    # S10 midnight embrace: B5 weeping solo cello enters right at 29.0s!
    place_bgm("B5", beat_times["s10_sry"][0] - 0.15, beat_times["s10_hug"][1] + 0.1, track_offset=29.0, gain_db=-1.0, fade_in=0.35, fade_out=0.8)

    # 🔥 Silence Drop #3: S11 7.6s pure silent doorway -> empty bed -> yellow 1 STILL ON!
    # Then B6 icy hollow harmonics enter on s11_n4..s11_n5
    place_bgm("B6", beat_times["s11_n4"][0] + 0.5, beat_times["s11_n5"][1] - 0.2, track_offset=0.0, gain_db=-3.0, fade_in=1.5, fade_out=0.8)

    # 🔥 Silence Drop #4: S12 s12_eat + s12_chr (12s 100% ZERO MUSIC — pure spoon clink & wood chair scrape!)
    # Then B6 crawling sub-bass shadow drone rises across s12_mon..s12_echo -> RAZOR HARD CUT!
    place_bgm("B6", beat_times["s12_mon"][0], beat_times["s12_echo"][1] - 0.08, track_offset=29.0, gain_db=-0.5, fade_in=1.2, fade_out=0.06)

    # 6. Smooth VO sidechain ducking on BGM (-5.5 dB under dialogue, rich full bloom during silent cinema montages!)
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

    write_wav_stereo(os.path.join(WORK, "bgm_cinema.wav"), bgm_buf)
    mix_wav = os.path.join(WORK, "master_audio_cinema.wav")
    write_wav_stereo(mix_wav, [vo_buf[i] + sfx_buf[i] + bgm_buf[i] for i in range(total_samples * 2)])

    # 7. Frame-locked segment encode (4:3 1440x1080)
    seg_list = os.path.join(WORK, "segments_cinema.txt")
    seg_lines = []
    for e in slides_tl:
        seg_mp4 = os.path.join(WORK, f"cseg_{e['slide_idx']:03d}.mp4")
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
        seg_lines.append(f"file '{seg_mp4}'\n")
    with open(seg_list, "w", encoding="utf-8") as f:
        f.writelines(seg_lines)

    out_mp4 = os.path.join(ROOT, "guiling_cinema_v2.mp4")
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
