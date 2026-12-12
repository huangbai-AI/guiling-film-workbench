#!/usr/bin/env python3
"""
Build 《归零》 Cinema Edition v6 — Pacing, Pauses & Breathing Cut (guiling_cinema_v6.mp4):
Zero new AI generation credits! Pure editorial & cinematic pacing overhaul based on v5 120-shot cut:
- Eliminates metronomic 1.3-1.8s uniform cuts across all 12 scenes
- Sharp fast-vs-slow contrast:
  * S02 Cafeteria fake praise tightened to rapid 0.65-1.0s whip-cuts -> abrupt 0.70s cold silence -> "虚伪。" + 0.65s pause
  * S05 Mrs. Dunn red '0' held 2.70s (slow push-in) -> window pullout held 3.20s (true slow pull-out)
  * S06 Street calm 2.00s -> razor-sharp 1.35s scream -> 1.05s flee -> 0.95s quiet indoor window pause before narration;
    midnight footsteps slow-fast-jolt (2.40s -> 1.00s -> 0.85s)
  * S07 Square tense stare held 2.30s -> crimson '0' eruption rapid chaos cuts (0.65-0.90s)
  * S09 Porch urgent knock (1.50s) -> suffocating hug freeze (2.50s) -> heartbreaking silent swallow held 3.30s (slow push-in)
  * S10 Living room scream -> Mom crimson '0' DEAD SILENCE 3.00s + Hero horrified freeze 2.50s (5.5s breathless suspension!)
  * S11 Grief touch held 3.30s -> "为什么，1 还在。" -> Mom's empty bed vs yellow '1' held 3.60s pure visual dread (slow pull-out)
  * S12 Finale rubber-band tension: whisper + 1.0s pause -> Mom echo -> spoon clink + 2.75s DEAD FREEZE aligned to exact 2.75s
    chair-scrape peak -> monster pulls chair (2.30s) -> looms opposite (1.95s) -> sharp 0.85s Hero jolt ->
    EXPONENTIALLY ACCELERATING 9-shot clue flash-cuts (0.55->0.48->0.42->0.36->0.31->0.27->0.23->0.20->0.18s = 3.00s) ->
    SMASH into monster seated 3.20s tinnitus freeze -> monster smile 2.70s slow creep-in -> RAZOR CUT to 1.10s pure black silence!
- Subtle 2x-supersampled cinematic slow push-in / pull-out (3.5%-6%) ONLY on key >=2.4s emotional/dread holds
  with rock-solid locked subtitle & badge overlay (short & rapid cuts stay crisp static hard cuts).
- Frame-locked 4:3 Cinema HD (1440x1080, 30fps, 0.0000s A/V drift).
"""
import concurrent.futures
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
FRAMES_V5 = os.path.join(ROOT, "assets/frames_v5")
VO_FINE = os.path.join(ROOT, "assets/vo_fine")
VO_CINEMA = os.path.join(ROOT, "assets/vo_cinema")
VO_V4 = os.path.join(ROOT, "assets/vo_v4")
VO_V5 = os.path.join(ROOT, "assets/vo_v5")
SFX_DIR = os.path.join(ROOT, "assets/sfx")
S01_WAV = os.path.join(ROOT, "assets/vo/s01_ref_original_24s.wav")
BGM_DIR = os.path.join(ROOT, "assets/bgm")
WORK = os.path.join(ROOT, "build_cinema_v6")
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
    if key.startswith("v5_"):
        return os.path.join(VO_V5, f"{key}.mp3")
    if key.startswith("v4_"):
        return os.path.join(VO_V4, f"{key}.mp3")
    if key.startswith("cvo_"):
        return os.path.join(VO_CINEMA, f"{key}.mp3")
    return os.path.join(VO_FINE, f"{key}.mp3")


def frame_path(shot_ref):
    if isinstance(shot_ref, str):
        for d in (FRAMES_V5, FRAMES_V4):
            p = os.path.join(d, f"{shot_ref}.jpg")
            if os.path.exists(p):
                return p
    return os.path.join(FRAMES_FINE, f"fshot_{int(shot_ref):03d}.jpg")


# S01 EXACT 24.04s original reference audio (unchanged rhythm locked to original sound)
S01_CUTS = [
    (1,  "S01 · 镜001", 2.20, "在这个镇上，每个人头顶都有一个数字。", None),
    (2,  "S01 · 镜002", 2.10, "在这个镇上，每个人头顶都有一个数字。", None),
    (3,  "S01 · 镜003", 2.90, "它代表着镇上有多少人喜欢你，", None),
    (4,  "S01 · 镜004", 2.80, "所以，这是你见过最友善的镇子。", None),
    (5,  "S01 · 镜005", 1.20, "而一旦数字归零，", None),
    (6,  "S01 · 镜006", 1.80, "就再也升不回去了。", None),
    (7,  "S01 · 镜007", 1.20, "就再也升不回去了。", None),
    (8,  "S01 · 镜008", 2.60, "到了早上，你的床就空了，", None),
    (9,  "S01 · 镜009", 3.00, "据说会有恐怖的东西来找你。", None),
    (10, "S01 · 镜010", 4.24, "而我头上的数字，一直都是 1。", "in_soft"),
]

# Beat tuple:
# (bid, vo_key_or_None, target_db, subtitle_or_None, sub_color, pre_pad_or_dur, post_pad, cuts, fin, fout, vo_lead_sec)
# cuts item: (shot_ref, weight_or_dur, badge) OR (shot_ref, weight_or_dur, badge, sub_override, motion_or_None)
# Note: sub_override == "__DEFAULT__" means inherit beat's subtitle; None means intentionally NO subtitle!
DEF = "__DEFAULT__"

BEATS = [
    # Title Card (held with weight; cafeteria buzz J-Cuts in last 0.65s)
    ("title", None, 0.0, None, WHITE, 2.90, 0.0, [("title", 1.0, None, None, None)], 0.08, 0.38, 0.0),

    # === S02: 学校食堂（快切浮夸喧闹 → 骤停冷寂 0.70s → “虚伪。” → 诗意放慢消散）(#011-#019) ===
    ("s02_est",  None,           0.0,   None, WHITE, 1.80, 0.0, [(11, 1.0, "S02 · 镜011", None, None)], 0.22, 0.0, 0.0),
    # Rapid overlapping whip-pan montage (0.65-1.0s brisk cuts to feel loud & fake!)
    ("s02_bA",   "v4_012_boyA",  -17.6, "“天呐，你今天真是太美丽了！”", GOLD, 0.02, 0.0,
     [("v4_012b_whip_praise", 0.38, "S02 · 镜012", DEF, None),
      (12, 0.34, "S02 · 镜013", DEF, None),
      ("v4_012b_whip_praise", 0.28, "S02 · 镜012", DEF, None)], 0.0, 0.0, 0.0),
    ("s02_gB",   "v4_012_girlB", -17.6, "“谢谢，我最喜欢你了！”", GOLD, 0.0, 0.0,
     [(12, 0.52, "S02 · 镜013", DEF, None),
      ("v4_012b_whip_praise", 0.48, "S02 · 镜012", DEF, None)], 0.0, 0.0, 0.0),
    ("s02_gC",   "v4_013_girlC", -17.6, "“姐妹，放学一起走呀！”", GOLD, 0.0, 0.0,
     [(13, 0.55, "S02 · 镜014", DEF, None),
      ("v4_012b_whip_praise", 0.45, "S02 · 镜012", DEF, None)], 0.0, 0.0, 0.0),
    ("s02_gD",   "v4_013_girlD", -17.6, "“必须啊，我们是最好的朋友！”", GOLD, 0.0, 0.04,
     [(13, 0.56, "S02 · 镜014", DEF, None),
      ("v4_012b_whip_praise", 0.44, "S02 · 镜012", DEF, None)], 0.0, 0.0, 0.0),
    # ABRUPT STOP! 0.70s cold silent beat looking at the fake crowd -> dry scoff "虚伪。" -> 0.65s lingering silence!
    ("s02_fake", "v4_014_hero",  -17.4, "“虚伪。”", WHITE, 0.70, 0.65,
     [(14, 0.68, "S02 · 镜015", None, None),
      (14, 2.75, "S02 · 镜015", "“虚伪。”", None)], 0.0, 0.0, 0.0),
    ("s02_7yr",  "v4_015_narr",  -17.6, "七年来，我都是一个人吃午饭。", WHITE, 0.15, 0.55,
     [(15, 1.0, "S02 · 镜016", DEF, None)], 0.0, 0.0, 0.0),
    # Slow down poetically: lonely wide -> crowd fading dusk (gentle push-in) -> bright yellow "1" match-cut hold!
    ("s02_fade", "v4_016_narr",  -17.6, "可我从来没害怕过，因为我知道，", WHITE, 0.15, 0.50,
     [(16, 0.30, "S02 · 镜017", "可我从来没害怕过，", None),
      ("v4_016b_fade_alone_dusk", 0.44, "S02 · 镜018", "因为我知道，", "in_soft"),
      ("v4_017b_matchcut_yellow1", 0.26, "S02 · 镜019", "因为我知道，", None)], 0.0, 0.0, 0.0),

    # === S03: 童年暖灯 ＋ 丰盛晚饭（明快吃饭 → 放慢凝视肉丸）＋ 2.0s 静默微瞟跨场 J-Cut（#020-#029）===
    ("s03_mom1", "v4_018_narr",  -17.6, "我头顶上那个 1，是我妈。", WHITE, 0.12, 0.48,
     [(19, 1.0, "S03 · 镜020", DEF, None)], 0.14, 0.0, 0.0),
    ("s03_grow", "v4_020_narr",  -17.8, "从小到大，她几乎把所有的心思都放在了我身上。", WHITE, 0.12, 0.45,
     [(20, 0.72, "S03 · 镜021", DEF, None), (21, 0.28, "S03 · 镜022", None, None)], 0.0, 0.0, 0.0),
    ("s03_mhi",  "v4_022_mom",   -18.2, "“回来啦？快趁热吃。”", GOLD, 0.15, 0.35,
     [("v4_022_rich_dinner", 1.0, "S03 · 镜023", DEF, None)], 0.0, 0.0, 0.0),
    # Varied rhythm: lively eating (1.25s) -> careful scooping (1.65s) -> tender pause staring at last meatball (1.95s)!
    ("s03_eat",  None,           0.0,   None, WHITE, 4.85, 0.0,
     [("v5_024_eating_dinner", 1.25, "S03 · 镜024", None, None),
      ("v5_025_finished_last_meatball", 1.65, "S03 · 镜025", None, None),
      ("v5_026_stare_last_meatball", 1.95, "S03 · 镜026", None, None)], 0.0, 0.0, 0.0),
    ("s03_mln",  "fvo_03e_mom",  -18.2, "“你呀，总是把最喜欢的留到最后。”", GOLD, 0.12, 0.35,
     [(26, 1.0, "S03 · 镜027", DEF, None)], 0.0, 0.0, 0.0),
    # Savoring last meatball — gentle slow push-in (2.60s warmth before the chill!)
    ("s03_enj",  None,           0.0,   None, WHITE, 2.60, 0.0,
     [("v4_027_enjoy_meatball", 1.0, "S03 · 镜028", None, "in_soft")], 0.0, 0.0, 0.0),
    # Subtle silent chill: 1.95s complete silence watching Mom glance at "4" -> tail 1.05s starts J-Cut "可在这个镇上……"!
    ("s03_glnc", None,           0.0,   None, WHITE, 3.00, 0.0,
     [(28, 1.95, "S03 · 镜029", None, "in_soft"),
      (28, 1.05, "S03 · 镜029", "可在这个镇上……", None)], 0.0, 0.0, 0.0),

    # === S04: 校园霸凌（急促碰撞）＋ 暖灯安慰（微推防死图）＋ 窗外黑影缓拉（#030-#036）===
    ("s04_brg",  "v4_029_narr",  -17.6, "……也确实没人喜欢我。", WHITE, 0.0, 0.45,
     [(29, 1.0, "S04 · 镜030", DEF, None)], 0.10, 0.0, 1.05),
    # Snappy bullying impact! Locker smash cuts faster into shoe stepping on books (0.95s)
    ("s04_bulA", "v4_030_bullyA",-16.2, "“整天臭着一张脸，难怪是‘万年老 1’！”", GOLD, 0.45, 0.05,
     [(30, 0.72, "S04 · 镜031", DEF, None), (31, 0.28, "S04 · 镜032", None, None)], 0.0, 0.0, 0.0),
    ("s04_bulB", "v4_032_bullyB",-16.6, "“走吧，小心，别把咱俩数字拉低了。”", GOLD, 0.06, 0.45,
     [(32, 1.0, "S04 · 镜033", DEF, None)], 0.0, 0.0, 0.0),
    # Home crying beat: give 2.00s quiet weeping before Mom wraps her arms around him
    ("s04_cry",  None,           0.0,   None, WHITE, 2.00, 0.0, [(33, 1.0, "S04 · 镜034", None, None)], 0.15, 0.0, 0.0),
    ("s04_mhug", "fvo_04c_mom",  -18.2, "“别理他们。再怎么样，你还有我呢，有一个就够了。”", GOLD, 0.15, 0.40,
     [(34, 1.0, "S04 · 镜035", DEF, "in_soft")], 0.0, 0.0, 0.0),
    # Slow pull-out revealing the 2m shadow quietly standing outside the warm window -> J-Cut #1!
    ("s04_shdw", "v4_035_narr",  -17.8, "我也以为日子会一直这样下去。", WHITE, 0.45, 1.25,
     [(35, 1.0, "S04 · 镜036", DEF, "out_soft")], 0.0, 0.18, 0.0),

    # === S05: 邓恩先生离世（缓沉滑落 → 急切抓手 → 红0狠定 2.70s → 穿窗慢拉 3.20s）(#037-#043) ===
    ("s05_brg",  "v4_036_narr",  -17.8, "直到上个月，隔壁的邓恩先生卧床走了。", WHITE, 0.12, 0.45,
     [(36, 0.56, "S05 · 镜037", DEF, None), (37, 0.44, "S05 · 镜038", DEF, None)], 0.15, 0.0, 0.70),
    # Emotional breathing curve: 1.90s hand slips -> 1.15s sudden grab -> 2.70s CRIMSON 0 HOLD -> 1.05s tear eye -> 3.20s WINDOW PULLOUT!
    ("s05_weep", None,           0.0,   None, WHITE, 10.00, 0.0,
     [(38, 1.90, "S05 · 镜039", None, None),
      (39, 1.15, "S05 · 镜040", None, None),
      (40, 2.70, "S05 · 镜041", None, "in_soft"),
      (41, 1.05, "S05 · 镜042", None, None),
      ("v4_042_pullout_street", 3.20, "S05 · 镜043", None, "out_med")], 0.0, 0.22, 0.0),

    # === S06: 清晨空床 → 街头“平-炸-乱” → 室内 0.95s 沉静缓冲 → 深夜“缓-紧-惊”脚步 (#044-#053) ===
    ("s06_dunn", "v4_044_narr",  -17.6, "邓恩太太喜欢镇上几乎每一个人。", WHITE, 0.65, 0.40,
     [(44, 1.0, "S06 · 镜044", DEF, None)], 0.18, 0.0, 0.0),
    # Street contrast: calm 2.00s -> sudden 1.35s scream shock -> 1.05s frantic scatter!
    ("s06_scrm", None,           0.0,   None, WHITE, 4.40, 0.0,
     [(45, 2.00, "S06 · 镜045", None, None),
      ("v4_046_woman_scream0", 1.35, "S06 · 镜046", None, None),
      (46, 1.05, "S06 · 镜047", None, None)], 0.0, 0.0, 0.0),
    # 0.95s quiet indoor decompression looking out window BEFORE narration speaks!
    ("s06_h1",   "v4_047a_narr", -17.6, "那天早上，所有人的数字都减了 1。", WHITE, 0.95, 0.48,
     [("v4_047_home_window_look", 0.95, "S06 · 镜048", None, None),
      ("v4_047_home_window_look", 2.95, "S06 · 镜048", "那天早上，所有人的数字都减了 1。", "in_soft")], 0.12, 0.0, 0.0),
    ("s06_h2",   "v5_048_hero",  -17.6, "除了我……连邓恩太太也不喜欢我。", WHITE, 0.12, 0.70,
     [("v4_047_home_window_look", 1.0, "S06 · 镜048", DEF, None)], 0.0, 0.25, 0.0),
    # Midnight terror pacing: SLOW dread overhead (2.40s) -> TIGHT smooth-shadow step (1.00s) -> SHARP jolt sitting up (0.85s)!
    ("s06_step", None,           0.0,   None, WHITE, 4.25, 0.0,
     [(48, 2.40, "S06 · 镜049", None, "in_soft"),
      ("v5_050_shadow_walk_smooth", 1.00, "S06 · 镜050", None, None),
      (50, 0.85, "S06 · 镜051", None, None)], 0.18, 0.0, 0.0),
    ("s06_14b",  "v5_052_053_narr", -17.8, "当晚，有 14 张床空了。奇怪的是，那个东西每天半夜，都会在我窗外停很久。", WHITE, 0.22, 1.45,
     [(51, 0.45, "S06 · 镜052", "当晚，有 14 张床空了。奇怪的是，", None),
      (52, 0.55, "S06 · 镜053", "那个东西每天半夜，都会在我窗外停很久。", "in_soft")], 0.0, 0.0, 0.0),

    # === S07: 市政厅广场（窒息对视拉长 2.3s → 落字瞬间 0.65-0.9s 急促崩塌乱切）(#054-#064) ===
    ("s07_brg",  "v4_053_narr",  -17.6, "镇子眼看就要空了。镇长把所有人叫到了市政厅广场上。", WHITE, 0.08, 0.25,
     [(53, 1.0, "S07 · 镜054", DEF, None)], 0.12, 0.0, 0.95),
    ("s07_may1", "v4_054a_mayor",-15.0, "“我们必须采取行动！”", GOLD, 0.08, 0.18,
     [(54, 1.0, "S07 · 镜055", DEF, None)], 0.0, 0.0, 0.0),
    ("s07_may2", "v4_054b_mayor",-15.0, "“看着你旁边的人，试着互相喜欢吧！”", GOLD, 0.06, 0.35,
     [(55, 0.56, "S07 · 镜056", DEF, None), (54, 0.44, "S07 · 镜055", DEF, None)], 0.0, 0.0, 0.0),
    ("s07_sqM",  "v4_056_sqM",   -17.2, "“我、我其实挺喜欢你的……”", GOLD, 0.18, 0.22,
     [(56, 1.0, "S07 · 镜057", DEF, None)], 0.0, 0.0, 0.0),
    ("s07_sqF",  "v4_057_sqF",   -16.8, "“你别这么盯着我看……”", GOLD, 0.10, 0.32,
     [(57, 1.0, "S07 · 镜058", DEF, None)], 0.0, 0.0, 0.0),
    # Build suffocating stare (46% = ~2.35s) -> SHARP crimson 0 drop (1.4s + 0.95s) right on "你其实讨厌他。"!
    ("s07_hate", "v4_058_narr",  -17.4, "当你拼命想喜欢一个人时，反而会清清楚楚地发现，你其实讨厌他。", WHITE, 0.10, 0.12,
     [(57, 0.48, "S07 · 镜058", "当你拼命想喜欢一个人时，", None),
      (58, 0.34, "S07 · 镜059", "反而会清清楚楚地发现，你其实讨厌他。", None),
      (59, 0.18, "S07 · 镜060", None, None)], 0.0, 0.0, 0.0),
    # Rapid panic eruption cuts (0.85s + 0.75s + 0.70s!) -> Mom grabs him running!
    ("s07_flee", None,           0.0,   None, WHITE, 2.30, 0.0,
     [("v4_060b_square_chaos_wide", 0.90, "S07 · 镜061", None, None),
      (60, 0.70, "S07 · 镜062", None, None),
      ("v4_060b_square_chaos_wide", 0.70, "S07 · 镜061", None, None)], 0.0, 0.0, 0.0),
    ("s07_mrun", "v4_061_mom",   -16.0, "“快回家！”", GOLD, 0.04, 0.08,
     [(61, 1.0, "S07 · 镜063", DEF, None)], 0.0, 0.0, 0.0),
    ("s07_m1",   "fvo_07f_hero", -17.6, "我偏过头，看见妈妈头顶的 4，也掉得只剩下 1。那是我给她的 1。", WHITE, 0.12, 0.65,
     [("v4_062_mom_run_1", 1.0, "S07 · 镜064", DEF, "in_soft")], 0.0, 0.22, 0.0),

    # === S08: 空食堂重逢西奥（静谧回落 → 轻快阳光蒙太奇 → 双亮“2”温暖定格 2.4s）(#065-#074) ===
    ("s08_brg",  "v5_065_narr",  -17.8, "广场事件以后，曾经拥挤的食堂彻底空了，只剩我和同班的西奥。他头顶也只剩下 1。", WHITE, 0.45, 0.35,
     [(63, 0.44, "S08 · 镜065", "广场事件以后，曾经拥挤的食堂彻底空了，", None),
      (64, 0.56, "S08 · 镜066", "只剩我和同班的西奥。他头顶也只剩下 1。", None)], 0.20, 0.0, 0.0),
    ("s08_th1",  "v4_065_theo",  -17.4, "“现在反而清净了。”", CYAN, 0.15, 0.25,
     [(65, 0.50, "S08 · 镜067", DEF, None), (66, 0.50, "S08 · 镜068", None, None)], 0.0, 0.0, 0.0),
    # Warm gentle nod — 1.80s calm release
    ("s08_nod",  None,           0.0,   None, WHITE, 1.80, 0.0, [(67, 1.0, "S08 · 镜069", None, None)], 0.0, 0.0, 0.0),
    # Breezy upbeat bike montage (brisk wheels cut 0.85s!)
    ("s08_two1", "v4_068_narr",  -17.5, "后来，我头顶第一次变成了 2。", WHITE, 0.20, 0.35,
     [(68, 0.68, "S08 · 镜070", DEF, None), (69, 0.32, "S08 · 镜071", None, None)], 0.0, 0.0, 0.0),
    ("s08_like", "v4_070_narr",  -17.5, "原来，我也可以被别人真心喜欢。", WHITE, 0.20, 0.45,
     [(70, 1.0, "S08 · 镜072", DEF, None)], 0.0, 0.0, 0.0),
    ("s08_ball", "v4_071_theo",  -17.4, "“怎么总是把爱吃的留到最后啊？”", CYAN, 0.15, 0.22,
     [(71, 1.0, "S08 · 镜073", DEF, None)], 0.0, 0.0, 0.0),
    ("s08_thx",  "cvo_08_hero_thx",-17.5,"“谢谢。”", WHITE, 0.12, 0.10,
     [(72, 1.0, "S08 · 镜074", DEF, None)], 0.0, 0.0, 0.0),
    # Hold the precious double "2" warmth for 2.35s so destroying it in S09 hurts twice as hard!
    ("s08_hold", None,           0.0,   None, WHITE, 2.35, 0.0, [(72, 1.0, "S08 · 镜074", None, "in_soft")], 0.0, 0.18, 0.0),

    # === S09: 门廊挡门（急促撕扯与拍门 → 2.5s 门内窒息 → 3.3s 心碎无声咽口水死寂！）(#075-#085) ===
    ("s09_brg",  "v5_075_narr",  -17.8, "那天，西奥带着烤好的饼干送我到家门口。", WHITE, 0.30, 0.25,
     [(73, 1.0, "S09 · 镜075", DEF, None)], 0.18, 0.0, 0.0),
    ("s09_box",  "v4_074_theo",  -17.4, "“喏，趁热吃。”", CYAN, 0.10, 0.10,
     [(74, 1.0, "S09 · 镜076", DEF, None)], 0.0, 0.0, 0.0),
    # Explosive frantic outburst — snappy tight cuts!
    ("s09_mpan", "v4_075_mom",   -15.0, "“别来找我儿子了！外面天天有人消失，你离他远点！”", GOLD, 0.04, 0.08,
     [(75, 0.27, "S09 · 镜077", "“别来找我儿子了！”", None),
      (76, 0.46, "S09 · 镜078", "“外面天天有人消失，你离他远点！”", None),
      (77, 0.27, "S09 · 镜079", None, None)], 0.0, 0.0, 0.0),
    ("s09_hurt", "v4_078_theo",  -17.4, "“阿姨……我只是烤了饼干想送给他……”", CYAN, 0.16, 0.18,
     [(78, 1.0, "S09 · 镜080", DEF, None)], 0.0, 0.0, 0.0),
    # Urgent knocking (tight 1.75s) -> suffocating freeze inside door (2.50s) -> 3.30s HEARTBREAKING SILENT SWALLOW!
    ("s09_knk",  "v4_079_theo",  -16.0, "“你跟阿姨说句话啊！”", CYAN, 0.35, 0.08,
     [("v4_079_theo_knock_door", 1.0, "S09 · 镜081", DEF, None)], 0.0, 0.0, 0.0),
    ("s09_hug",  None,           0.0,   None, WHITE, 2.50, 0.0,
     [("v4_080_mom_hug_dazed", 1.0, "S09 · 镜082", None, "in_soft")], 0.0, 0.0, 0.0),
    ("s09_gulp", None,           0.0,   None, WHITE, 3.30, 0.0,
     [(81, 1.0, "S09 · 镜083", None, "in_soft")], 0.0, 0.0, 0.0),
    # Brief placing cookie box (1.20s) -> lingering foggy departure & "2" dropping to "1" (2.50s) -> SMASH SLAM!
    ("s09_gone", None,           0.0,   None, WHITE, 3.70, 0.0,
     [(82, 1.20, "S09 · 镜084", None, None),
      (83, 2.50, "S09 · 镜085", None, None)], 0.0, 0.0, 0.0),

    # === S10: 客厅决裂（短摔门 1.0s → 诡异长喘 2.3s → 爆发嘶吼 → 5.5s 红0死寂窒息 → 崩溃紧拥）(#086-#095) ===
    ("s10_slam", None,           0.0,   None, WHITE, 3.30, 0.0,
     [(84, 1.00, "S10 · 镜086", None, None),
      (85, 2.30, "S10 · 镜087", None, None)], 0.0, 0.0, 0.0),
    ("s10_fake", "v4_086_mom",   -18.2, "“别难过，再怎么样，你还有我呢。”", GOLD, 0.25, 0.25,
     [(86, 1.0, "S10 · 镜088", DEF, None)], 0.0, 0.0, 0.0),
    # Explosive scream — zero lag into Mom's stunned tear
    ("s10_yell", "v4_087_hero_yell",-13.8,"“够了！什么有一个就够了！你一直不让我交朋友，所以我才没人喜欢！我恨你！”", WHITE, 0.05, 0.45,
     [(87, 0.20, "S10 · 镜089", "“够了！什么有一个就够了！”", None),
      (88, 0.56, "S10 · 镜090", "“你一直……不让我交朋友，所以我才没人喜欢！我恨你！”", None),
      (89, 0.24, "S10 · 镜091", None, None)], 0.0, 0.0, 0.0),
    # 🔥 FULL 5.50s BREATHLESS DEAD SILENCE: Mom turns crimson "0" (3.00s slow push) -> Hero frozen pale in red glow (2.50s)!
    ("s10_red0", None,           0.0,   None, WHITE, 5.50, 0.0,
     [(90, 3.00, "S10 · 镜092", None, "in_soft"),
      (91, 2.50, "S10 · 镜093", None, "in_soft")], 0.0, 0.0, 0.0),
    ("s10_sry",  "cvo_10_hero_sorry",-17.2,"“妈……对不起……我不是故意的，对不起，对不起……”", WHITE, 0.15, 0.35,
     [(92, 1.0, "S10 · 镜094", DEF, "in_soft")], 0.0, 0.0, 0.0),
    ("s10_hug",  None,           0.0,   None, WHITE, 3.10, 0.0, [(93, 1.0, "S10 · 镜095", None, "in_soft")], 0.0, 0.40, 0.0),

    # === S11: 清晨空床（先沉潜悲伤 5.0s → 断乐震惊 → “为什么，1 还在。” → 3.60s 无台词空床反差硬扛！）(#096-#103) ===
    ("s11_bed",  None,           0.0,   None, WHITE, 3.60, 0.0,
     [(94, 1.50, "S11 · 镜096", None, None),
      (95, 2.10, "S11 · 镜097", None, None)], 0.30, 0.0, 0.0),
    ("s11_grf",  None,           0.0,   None, WHITE, 4.70, 0.0,
     [("v4_096_grief_empty_bed", 3.30, "S11 · 镜098", None, "in_soft"),
      (96, 1.40, "S11 · 镜099", None, None)], 0.0, 0.0, 0.0),
    ("s11_st1",  "v5_100_narr",  -17.6, "为什么，1 还在。", WHITE, 0.45, 0.55,
     [(97, 1.0, "S11 · 镜100", DEF, None)], 0.0, 0.0, 0.0),
    # ❄️ 3.60s PURE VISUAL CHILL: Mom's empty bed vs glowing yellow "1" — slow pull-out, zero dialogue!
    ("s11_ctr",  None,           0.0,   None, WHITE, 3.60, 0.0,
     [("v5_102_bed_vs_yellow1_contrast", 1.0, "S11 · 镜101", None, "out_med")], 0.0, 0.0, 0.0),
    ("s11_tod",  "v4_099_narr",  -17.5, "到了今天，镇上一个人都不剩了。可我的数字，还是 1。", WHITE, 0.35, 0.90,
     [(99, 0.38, "S11 · 镜102", "到了今天，镇上一个人都不剩了。", None),
      (100, 0.62, "S11 · 镜103", "可我的数字，还是 1。", "out_soft")], 0.0, 0.35, 0.0),

    # === S12: 终局“橡皮筋拉满再绷断”(#104-#120) ===
    # Midnight hollow whisper + 1.00s heavy pause
    ("s12_eat",  "v5_104_hero_why", -18.5, "“为什么……”", WHITE, 0.70, 1.00,
     [(101, 1.0, "S12 · 镜104", DEF, None)], 0.30, 0.0, 0.0),
    ("s12_echo", "fvo_12d_mom_echo",-17.2,"“你呀，总是把最喜欢的，留到最后。”", GOLD, 0.25, 0.85,
     [(102, 1.0, "S12 · 镜105", DEF, "in_soft")], 0.0, 0.0, 0.0),
    # 🔥 Silence Drop #5:
    # #106 Spoon clink + 2.75s DEAD FREEZE (exact match to 2.75s chair-scrape onset in sfx_06!)
    # -> #107 Monster approaches & pulls chair (2.30s) -> #108 Looms opposite (1.95s) -> #109 SHARP 0.85s Hero jolt!
    ("s12_chr",  None,           0.0,   None, WHITE, 7.85, 0.0,
     [(103, 2.75, "S12 · 镜106", None, "in_soft"),
      ("v5_108_monster_approach_chair", 2.30, "S12 · 镜107", None, None),
      ("v5_109_monster_standing_opposite", 1.95, "S12 · 镜108", None, None),
      (106, 0.85, "S12 · 镜109", None, None)], 0.0, 0.0, 0.0),
    # ⚡ EXPONENTIALLY ACCELERATING 9-shot clue flash-cuts (exact 3.00s total; last 3 frames lightning fast!)
    ("s12_rush", None,           0.0,   None, WHITE, 3.00, 0.0,
     [
         (28,                              0.55, "回闪 · 镜110 妈妈微瞟“4”", None, None),
         (35,                              0.48, "回闪 · 镜111 窗外早已驻足", None, None),
         ("v4_047_home_window_look",       0.42, "回闪 · 镜112 全镇减1唯我不变", None, None),
         (52,                              0.36, "回闪 · 镜113 每晚窗外凝视", None, None),
         ("v5_102_bed_vs_yellow1_contrast",0.31, "回闪 · 镜114 空床与亮黄“1”", None, None),
         (100,                             0.27, "回闪 · 镜115 空城仍亮“1”", None, None),
         ("v4_027_enjoy_meatball",         0.23, "回闪 · 镜116 最喜欢的留最后", None, None),
         (102,                             0.20, "回闪 · 镜117 孤碗最后肉丸", None, None),
         ("v5_108_monster_approach_chair", 0.18, "回闪 · 镜118 暗影拉开木椅", None, None),
     ], 0.0, 0.0, 0.0),
    # 💥 SMASH INTO #119: Smooth hairless monster seated opposite — 3.20s tinnitus dead-freeze slow creep-in!
    ("s12_mon",  None,           0.0,   None, WHITE, 3.20, 0.0,
     [("v5_112_monster_seated_smooth", 1.0, "S12 · 镜119", None, "in_soft")], 0.0, 0.0, 0.0),
    # 😱 FINAL #120 MONSTER SMILE: 2.70s slow zoom creep-in (inhuman breath 2.0-3.5s -> MASSIVE SLAM at 4.0-4.7s -> RAZOR CUT TO BLACK!)
    ("s12_smil", None,           0.0,   None, WHITE, 2.70, 0.0,
     [("v5_113_monster_smile_smooth", 1.0, "S12 · 镜120", None, "in_med")], 0.0, 0.0, 0.0),
    # 1.10s PURE BLACK SILENCE after the smash cut so the chill lingers before end title!
    ("blk_hold", None,           0.0,   None, WHITE, 1.10, 0.0, [("black", 1.0, None, None, None)], 0.0, 0.0, 0.0),
    ("end",      None,           0.0,   None, WHITE, 2.40, 0.0, [("end", 1.0, None, None, None)], 0.30, 0.45, 0.0),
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


def make_overlay_png(badge, subtitle, sub_color, slide_idx):
    ov_path = os.path.join(WORK, f"v6ov_{slide_idx:03d}.png")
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

    ov.save(ov_path)
    return ov_path


def render_assets_for_slide(shot_ref, badge, subtitle, sub_color, slide_idx, motion):
    safe_ref = str(shot_ref).replace("/", "_")
    if shot_ref in ("title", "end", "black"):
        out_jpg = os.path.join(WORK, f"v6slide_{slide_idx:03d}_{safe_ref}.jpg")
        if shot_ref == "black":
            Image.new("RGB", (W, H), (0, 0, 0)).save(out_jpg, quality=94)
        elif shot_ref == "title":
            img = Image.new("RGB", (W, H), (8, 10, 14))
            d = ImageDraw.Draw(img)
            ft, fs = get_font(126), get_font(28)
            t1, t2 = "归 零", "剧本改编自网络"
            b1 = d.textbbox((0, 0), t1, font=ft)
            b2 = d.textbbox((0, 0), t2, font=fs)
            d.text(((W - (b1[2] - b1[0])) / 2, 395), t1, font=ft, fill=(246, 248, 252))
            d.text(((W - (b2[2] - b2[0])) / 2, 560), t2, font=fs, fill=(160, 170, 185))
            img.save(out_jpg, quality=94)
        else:
            img = Image.new("RGB", (W, H), (6, 8, 11))
            d = ImageDraw.Draw(img)
            fe = get_font(30)
            t = "《归零》电影节奏版 v6 · 完"
            b = d.textbbox((0, 0), t, font=fe)
            d.text(((W - (b[2] - b[0])) / 2, 515), t, font=fe, fill=(135, 148, 165))
            img.save(out_jpg, quality=94)
        return out_jpg, None

    src_jpg = frame_path(shot_ref)
    img = Image.open(src_jpg).convert("RGBA")
    iw, ih = img.size
    scale = max(W / iw, H / ih)
    nw, nh = int(round(iw * scale)), int(round(ih * scale))
    img = img.resize((nw, nh), Image.Resampling.LANCZOS)
    img = img.crop(((nw - W) // 2, (nh - H) // 2, (nw - W) // 2 + W, (nh - H) // 2 + H))

    if motion:
        # Save clean base image + separate locked overlay PNG so subtitle & badge NEVER drift during subtle zoom!
        base_jpg = os.path.join(WORK, f"v6base_{slide_idx:03d}_{safe_ref}.jpg")
        img.convert("RGB").save(base_jpg, quality=94)
        ov_png = make_overlay_png(badge, subtitle, sub_color, slide_idx)
        return base_jpg, ov_png
    else:
        out_jpg = os.path.join(WORK, f"v6slide_{slide_idx:03d}_{safe_ref}.jpg")
        ov_png = make_overlay_png(badge, subtitle, sub_color, slide_idx)
        ov = Image.open(ov_png).convert("RGBA")
        Image.alpha_composite(img, ov).convert("RGB").save(out_jpg, quality=93)
        return out_jpg, None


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
    for ci, (snum, badge, dur, sub, mot) in enumerate(S01_CUTS):
        nf = max(1, s01_total_frames - assigned_s01) if ci == len(S01_CUTS) - 1 else max(1, int(round(dur * FPS)))
        if ci < len(S01_CUTS) - 1:
            assigned_s01 += nf
        jpg, ov_png = render_assets_for_slide(snum, badge, sub, WHITE, slide_idx, mot)
        t0, t1 = cum_frames / FPS, (cum_frames + nf) / FPS
        slides_tl.append({
            "slide_idx": slide_idx, "beat": "S01", "shot": snum, "badge": badge,
            "jpg": jpg, "ov_png": ov_png, "motion": mot, "frames": nf, "t0": t0, "t1": t1, "dur": t1 - t0,
            "fade_in": 0.25 if ci == 0 else 0.0,
            "fade_out": 0.12 if ci == len(S01_CUTS) - 1 else 0.0,
        })
        cum_frames += nf
        slide_idx += 1
    beat_times["S01"] = (0.0, cum_frames / FPS)
    vo_placements.append((0.0, s01_samples))

    # 2. Title + S02-S12 Beats
    for beat in BEATS:
        bid, vo_key, target_db, sub, sub_col, pre_pad, post_pad, cuts, fin, fout, vo_lead = beat
        if vo_key:
            samples = load_audio_stereo_f32(vo_path(vo_key))
            g = min(db_to_lin(target_db - measure_rms_db(samples)), 4.5)
            samples = [x * g for x in samples]
            vo_dur = (len(samples) // 2) / SR
            beat_dur = max(0.8, pre_pad + max(0.4, vo_dur - vo_lead) + post_pad)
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
        for ci, c_item in enumerate(cuts):
            sref, wt, badge = c_item[0], c_item[1], c_item[2]
            c_sub_raw = c_item[3] if len(c_item) > 3 else DEF
            c_sub = sub if c_sub_raw == DEF else c_sub_raw
            mot = c_item[4] if len(c_item) > 4 else None
            nf = max(1, beat_frames - used) if ci == len(cuts) - 1 else max(1, int(round(beat_frames * (wt / w_sum))))
            if ci < len(cuts) - 1:
                used += nf
            jpg, ov_png = render_assets_for_slide(sref, badge, c_sub, sub_col, slide_idx, mot)
            t0, t1 = cum_frames / FPS, (cum_frames + nf) / FPS
            slides_tl.append({
                "slide_idx": slide_idx, "beat": bid, "shot": sref, "badge": badge,
                "jpg": jpg, "ov_png": ov_png, "motion": mot, "frames": nf, "t0": t0, "t1": t1, "dur": t1 - t0,
                "fade_in": fin if ci == 0 else 0.0,
                "fade_out": fout if ci == len(cuts) - 1 else 0.0,
            })
            cum_frames += nf
            slide_idx += 1
        beat_times[bid] = (b_t0, cum_frames / FPS)

    total_dur = cum_frames / FPS
    total_samples = int(round(total_dur * SR))
    print(f"Total Cinema Cut v6 duration: {total_dur:.3f}s ({cum_frames} frames, {len(slides_tl)} visual cuts)")

    with open(os.path.join(WORK, "timeline_v6.json"), "w", encoding="utf-8") as f:
        json.dump({"total_dur": total_dur, "beat_times": beat_times, "slides": slides_tl}, f, indent=2, ensure_ascii=False)

    # 3. Mix Voices
    vo_buf = [0.0] * (total_samples * 2)
    for ts, samples in vo_placements:
        si = int(round(ts * SR)) * 2
        ei = min(len(vo_buf), si + len(samples))
        for i in range(ei - si):
            vo_buf[si + i] += samples[i]
    write_wav_stereo(os.path.join(WORK, "voice_v6.wav"), vo_buf)

    # 4. Mix 14 Cinema Foley / Horror SFX tracks precisely aligned to new v6 pauses & beats!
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
        # Cafeteria buzz cuts dead RIGHT as s02_fake begins so 0.70s cold silence hits hard!
        ("sfx_01_cafeteria.mp3",          beat_times["s02_est"][0] - 0.65, beat_times["s02_fake"][0] - beat_times["s02_est"][0] + 0.72, -9.8, 0.55, 0.22, 0.0),
        ("sfx_09_autumn_wind_bell.mp3",   beat_times["s04_brg"][0] - 0.85, 4.5, -13.0, 0.50, 0.80, 0.0),
        ("sfx_02_locker_books.mp3",       beat_times["s04_bulA"][0], 2.9, -3.5, 0.03, 0.50, 0.0),
        # S05 Mrs. Dunn sobbing starts right as she grabs Mr. Dunn's hand (#040 = +1.90s into s05_weep) & trails across 3.20s window pullout!
        ("sfx_11_mrs_dunn_cry.mp3",       beat_times["s05_weep"][0] + 1.90, 6.0, -5.2, 0.30, 1.40, 0.0),
        ("sfx_10_morning_room_silence.mp3", beat_times["s06_dunn"][0] - 0.30, 3.6, -9.5, 0.35, 0.65, 0.5),
        # S06 street calm (2.00s) -> scream hits RIGHT on #046 (2.00s into s06_scrm; src_offset=0.85s -> scream peak hits at +0.15s!)
        ("sfx_12_street_scream_run.mp3",  beat_times["s06_scrm"][0] + 1.90, 2.75, -3.2, 0.04, 0.55, 0.85),
        ("sfx_03_night_footsteps.mp3",    beat_times["s06_step"][0], 9.4, -4.5, 0.35, 0.80, 0.0),
        ("sfx_04_square_panic.mp3",       beat_times["s07_flee"][0] - 0.60, beat_times["s07_mrun"][1] - beat_times["s07_flee"][0] + 0.60, -5.0, 0.18, 0.80, 0.0),
        ("sfx_09_autumn_wind_bell.mp3",   beat_times["s09_brg"][0] - 0.85, 3.6, -13.5, 0.60, 0.80, 2.5),
        ("sfx_13_theo_swallow_knock.mp3", beat_times["s09_knk"][0], 1.9, -2.5, 0.03, 0.30, 0.85),
        # Heartbreaking swallow centered inside the 3.30s dead-silent Theo closeup (#083)!
        ("sfx_13_theo_swallow_knock.mp3", beat_times["s09_gulp"][0] + 0.55, 2.4, -1.2, 0.12, 0.40, 7.40),
        ("sfx_05_door_slam.mp3",          beat_times["s10_slam"][0] - 0.12, 2.4, -1.4, 0.02, 0.40, 0.65),
        ("sfx_10_morning_room_silence.mp3", beat_times["s11_bed"][0], 5.8, -9.0, 0.40, 0.80, 0.0),
        ("sfx_09_autumn_wind_bell.mp3",   beat_times["s11_tod"][0], 5.8, -9.5, 0.40, 0.90, 0.0),
        # S12 🔥 Silence Drop #5: 0.00s spoon clink -> 2.4s dead silence -> EXACT 2.75s chair scrape hits frame 0 of #107 monster pulling chair!
        ("sfx_06_spoon_chair_scrape.mp3", beat_times["s12_chr"][0], 7.00, -1.2, 0.03, 0.40, 0.0),
        # ⚡ S12 3.00s exponential rapid-cut thriller riser + frantic heartbeat (final 3.10s of sfx_07 peaking at 12.0s!)
        ("sfx_07_horror_riser_stinger.mp3", beat_times["s12_rush"][0], 3.10, -3.5, 0.12, 0.06, 8.90),
        # 💥 S12 SMASH INTO #119 (3.20s monster seated): massive slam -> freezing tinnitus ring!
        ("sfx_08_horror_impact_ring.mp3", beat_times["s12_mon"][0], 3.00, +0.3, 0.01, 0.40, 0.0),
        # 😱 S12 FINAL #120 MONSTER SMILE (2.70s): src_offset=2.00s -> eerie breathy chuckle (0.2-1.5s) -> MASSIVE bass SLAM (2.0-2.7s) -> BLACK!
        ("sfx_14_monster_smile_sting.mp3", beat_times["s12_smil"][0], 2.72, +0.6, 0.08, 0.05, 2.00),
    ]
    for fname, ts, dur, gdb, fi, fo, soff in sfx_placements:
        p = os.path.join(SFX_DIR, fname)
        if os.path.exists(p) and os.path.getsize(p) > 4000:
            s = load_audio_stereo_f32(p)
            place_clip(sfx_buf, s, ts, max_dur=dur, gain_db=gdb, fade_in=fi, fade_out=fo, src_offset=soff)
            print(f"[SFX] Placed {fname} at {ts:.2f}s (dur={dur:.2f}s, off={soff:.2f}s)")
    write_wav_stereo(os.path.join(WORK, "sfx_v6.wav"), sfx_buf)

    # 5. Load & Place 7 Segmented BGMs (S02-S12)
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

    t_title0, _ = beat_times["title"]
    place_bgm("B6", t_title0, t_title0 + 1.9, track_offset=31.0, gain_db=-1.2, fade_in=0.04, fade_out=1.4)

    place_bgm("B2", beat_times["s02_7yr"][0], beat_times["s04_brg"][0] - 0.90, track_offset=0.0, gain_db=-2.4, fade_in=1.2, fade_out=0.8)
    place_bgm("B2", beat_times["s04_cry"][0], beat_times["s04_shdw"][1] - 1.25, track_offset=22.0, gain_db=-2.6, fade_in=0.9, fade_out=1.0)

    place_bgm("B3", beat_times["s04_shdw"][1] - 1.25, beat_times["s06_h2"][1] + 0.15, track_offset=0.0, gain_db=-2.4, fade_in=1.2, fade_out=1.0)
    place_bgm("B7", beat_times["s07_brg"][0] - 1.10, beat_times["s07_m1"][1] - 0.15, track_offset=0.0, gain_db=-2.2, fade_in=0.9, fade_out=0.8)
    place_bgm("B4", beat_times["s08_nod"][0], beat_times["s08_hold"][1] - 0.20, track_offset=0.0, gain_db=-2.2, fade_in=0.9, fade_out=0.9)
    place_bgm("B5", beat_times["s09_mpan"][0], beat_times["s09_gulp"][0] + 0.05, track_offset=0.0, gain_db=-2.4, fade_in=0.4, fade_out=0.25)
    place_bgm("B5", beat_times["s10_sry"][0] - 0.15, beat_times["s11_bed"][0] + 1.30, track_offset=29.0, gain_db=-1.0, fade_in=0.35, fade_out=1.3)

    # S11 grief -> RAZOR CUT right on s11_st1 ("为什么，1 还在。") -> icy B8 heartbeat over 3.60s empty-bed contrast -> B6 hollow empty town!
    place_bgm("B5", beat_times["s11_grf"][0] + 0.2, beat_times["s11_st1"][0] - 0.05, track_offset=42.0, gain_db=-7.5, fade_in=0.8, fade_out=0.15)
    place_bgm("B8", beat_times["s11_st1"][0], beat_times["s11_ctr"][1] + 0.10, track_offset=0.0, gain_db=-3.4, fade_in=0.20, fade_out=0.75)
    place_bgm("B6", beat_times["s11_ctr"][0] + 0.80, beat_times["s11_tod"][1] - 0.15, track_offset=0.0, gain_db=-2.8, fade_in=1.0, fade_out=0.8)

    # S12: Subtle warm-dark memory hum under Mom's echo -> 🔥 7.85s ZERO MUSIC for spoon freeze & monster chair pull ->
    # ⚡ 3.00s B8 climax across 9 exponential flash-cuts (offset=23.20s -> hits 26.20s peak EXACTLY on #119 monster reveal!)
    place_bgm("B2", beat_times["s12_echo"][0] - 0.1, beat_times["s12_echo"][1] - 0.25, track_offset=44.0, gain_db=-10.0, fade_in=0.5, fade_out=0.6)
    place_bgm("B8", beat_times["s12_rush"][0], beat_times["s12_mon"][0] + 1.45, track_offset=23.20, gain_db=+1.9, fade_in=0.12, fade_out=0.30)

    # 6. Smooth VO sidechain ducking on BGM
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

    write_wav_stereo(os.path.join(WORK, "bgm_v6.wav"), bgm_buf)
    mix_wav = os.path.join(WORK, "master_audio_v6.wav")
    write_wav_stereo(mix_wav, [vo_buf[i] + sfx_buf[i] + bgm_buf[i] for i in range(total_samples * 2)])

    # 7. Frame-locked segment encode (4:3 1440x1080) in parallel with subtle 2x-supersampled cinematic motion on key long holds
    seg_list = os.path.join(WORK, "segments_v6.txt")

    def encode_one(e):
        seg_mp4 = os.path.join(WORK, f"v6seg_{e['slide_idx']:03d}.mp4")
        spec_path = seg_mp4 + ".spec"
        mot = e.get("motion") or "static"
        spec_val = f"{e['jpg']}|{e.get('ov_png')}|{mot}|{e['frames']}|{e['fade_in']:.2f}|{e['fade_out']:.2f}"
        if os.path.exists(seg_mp4) and os.path.getsize(seg_mp4) > 2000 and os.path.exists(spec_path):
            if open(spec_path, encoding="utf-8").read().strip() == spec_val:
                return (seg_mp4, False)
        nf = e["frames"]
        den = max(1, nf - 1)
        if e.get("motion") and e.get("ov_png"):
            if mot == "in_soft":
                z_expr = f"1.0+0.042*on/{den}"
            elif mot == "in_med":
                z_expr = f"1.0+0.065*on/{den}"
            elif mot == "out_soft":
                z_expr = f"1.045-0.045*on/{den}"
            elif mot == "out_med":
                z_expr = f"1.065-0.065*on/{den}"
            else:
                z_expr = "1.0"
            fades = []
            if e["fade_in"] > 0:
                fades.append(f"fade=t=in:st=0:d={e['fade_in']:.2f}")
            if e["fade_out"] > 0:
                st = max(0.0, e["dur"] - e["fade_out"])
                fades.append(f"fade=t=out:st={st:.2f}:d={e['fade_out']:.2f}")
            fade_str = ("," + ",".join(fades)) if fades else ""
            fc = (
                f"[0:v]scale=2880:2160:flags=lanczos,"
                f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nf}:s={W}x{H}:fps={FPS}[bg];"
                f"[bg][1:v]overlay=0:0:shortest=1{fade_str},format=yuv420p[v]"
            )
            subprocess.check_call([
                "ffmpeg", "-y", "-v", "error",
                "-i", e["jpg"],
                "-loop", "1", "-framerate", str(FPS), "-i", e["ov_png"],
                "-filter_complex", fc,
                "-map", "[v]", "-frames:v", str(nf),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-r", str(FPS), "-video_track_timescale", "30000",
                seg_mp4
            ])
        else:
            vf = [f"scale={W}:{H},format=yuv420p"]
            if e["fade_in"] > 0:
                vf.append(f"fade=t=in:st=0:d={e['fade_in']:.2f}")
            if e["fade_out"] > 0:
                st = max(0.0, e["dur"] - e["fade_out"])
                vf.append(f"fade=t=out:st={st:.2f}:d={e['fade_out']:.2f}")
            subprocess.check_call([
                "ffmpeg", "-y", "-v", "error",
                "-loop", "1", "-framerate", str(FPS), "-i", e["jpg"],
                "-frames:v", str(nf),
                "-vf", ",".join(vf),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-r", str(FPS), "-video_track_timescale", "30000",
                seg_mp4
            ])
        with open(spec_path, "w", encoding="utf-8") as sf:
            sf.write(spec_val)
        return (seg_mp4, True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        enc_res = list(ex.map(encode_one, slides_tl))
    reencoded = sum(1 for _, did in enc_res if did)
    seg_lines = [f"file '{mp4}'\n" for mp4, _ in enc_res]
    print(f"Encoded {reencoded}/{len(slides_tl)} video segments in parallel (rest reused from cache).")
    with open(seg_list, "w", encoding="utf-8") as f:
        f.writelines(seg_lines)

    out_mp4 = os.path.join(ROOT, "guiling_cinema_v6.mp4")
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
