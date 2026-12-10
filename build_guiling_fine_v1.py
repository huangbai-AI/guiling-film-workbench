#!/usr/bin/env python3
"""
Build 《归零》 108-Shot 4:3 Fine-Cut Static Cinema Master (guiling_fine_v1.mp4):
- True 4:3 Cinema HD (1440x1080, 30fps, frame-locked 0.0000s A/V drift)
- S01 (0.00-24.04s) uses the EXACT original 24.04s audio from HappyWan-20261207-0001-1796658588968.mp4
  synced beat-for-beat across 10 rapid opening shots!
- S02-S12 splits each brisk VO beat across 1-3 rapid visual cuts (hand closeup -> reaction -> wide)
  achieving true cinema montage pacing (~2.4-3.2s average shot duration across all 108 shots!).
- Mixes 6 custom segmented BGMs (BGM02-BGM07) with smooth VO sidechain ducking + 4 dramatic Silence Drops!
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
VO_DIR = os.path.join(ROOT, "assets/vo_fine")
S01_WAV = os.path.join(ROOT, "assets/vo/s01_ref_original_24s.wav")
BGM_DIR = os.path.join(ROOT, "assets/bgm")
WORK = os.path.join(ROOT, "build_fine_v1")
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
GOLD  = (255, 224, 130, 255)  # Mom / Mayor dialogue
CYAN  = (185, 228, 255, 255)  # Theo dialogue

# S01 EXACT beat-locked cuts matching the 24.04s original reference audio!
# (shot_num, badge, dur_sec, subtitle)
S01_CUTS = [
    (1,  "S01 · 序幕 · 镜001", 2.20, "在这个镇上，每个人头顶都有一个数字。"),
    (2,  "S01 · 序幕 · 镜002", 2.10, "在这个镇上，每个人头顶都有一个数字。"),
    (3,  "S01 · 序幕 · 镜003", 2.90, "它代表着镇上有多少人喜欢你，"),
    (4,  "S01 · 序幕 · 镜004", 2.80, "所以，这是你见过最友善的镇子。"),
    (5,  "S01 · 序幕 · 镜005", 1.20, "而一旦数字归零，"),
    (6,  "S01 · 序幕 · 镜006", 1.80, "就再也升不回去了。"),
    (7,  "S01 · 序幕 · 镜007", 1.20, "就再也升不回去了。"),
    (8,  "S01 · 序幕 · 镜008", 2.60, "到了早上，你的床就空了，"),
    (9,  "S01 · 序幕 · 镜009", 3.00, "据说会有恐怖的东西来找你。"),
    (10, "S01 · 序幕 · 镜010", 4.24, "而我头上的数字，一直都是 1。"),
]

# S02-S12 Audio-Driven Multi-Cut Beats!
# Each beat has ONE VO clip (or None for Title/End) and a list of (shot_num, weight, badge) visual cuts
# so a 5-second voice line dynamically cuts across 2-3 detailed shots!
# (beat_id, vo_id, target_db, subtitle, sub_color, pre_pad, post_pad, cuts_list, fade_in, fade_out)
BEATS = [
    # Title Card after S01
    ("title", None, 0.0, None, WHITE, 3.00, 0.00, [("title", 1.0, None)], 0.08, 0.40),

    # --- S02: 学校食堂独食与吐槽虚伪 (shots 11-17) ---
    ("02a", "fvo_02a_hero", -17.5, "看着他们每天拼命找话题、互相赔笑、生怕得罪谁——说实话，我真觉得挺虚伪的。", WHITE, 0.25, 0.15,
     [(11, 0.30, "S02 · 食堂 · 镜011"), (12, 0.36, "S02 · 食堂 · 镜012"), (13, 0.34, "S02 · 食堂 · 镜013")], 0.30, 0.0),
    ("02b", "fvo_02b_hero", -17.5, "大家不过是为了保住头顶的数字，才拼了命地去跟别人社交。", WHITE, 0.12, 0.16,
     [(14, 0.55, "S02 · 食堂 · 镜014"), (15, 0.45, "S02 · 食堂 · 镜015")], 0.0, 0.0),
    ("02c", "fvo_02c_hero", -17.5, "所以我七年来一直是一个人吃午饭。可我从没怕过，因为我知道，那一个是我妈。", WHITE, 0.14, 0.32,
     [(16, 0.50, "S02 · 食堂 · 镜016"), (17, 0.50, "S02 · 食堂 · 镜017")], 0.0, 0.0),

    # --- S03: 婴儿童年闪回、暖灯晚餐与肉丸怪癖 (shots 18-28) ---
    ("03a", "fvo_03a_hero", -17.5, "从我还是个婴儿，一直到我十四岁，她几乎把所有的心思都放在了我身上。", WHITE, 0.20, 0.16,
     [(18, 0.34, "S03 · 回忆 · 镜018"), (19, 0.33, "S03 · 回忆 · 镜019"), (20, 0.33, "S03 · 回忆 · 镜020")], 0.0, 0.0),
    ("03b", "fvo_03b_hero", -17.5, "每天放学推开门，桌上永远热着饭菜。这世上如果还有什么数字绝不会作假，那就是我妈。", WHITE, 0.15, 0.20,
     [(21, 0.45, "S03 · 晚餐 · 镜021"), (22, 0.55, "S03 · 晚餐 · 镜022")], 0.0, 0.0),
    ("03c", "fvo_03c_hero", -17.5, "我这个人其实挺怪的，总会把最喜欢吃的东西留到最后，等别的全吃完了，再一口气吃光。", WHITE, 0.15, 0.15,
     [(23, 0.34, "S03 · 肉丸 · 镜023"), (24, 0.36, "S03 · 肉丸 · 镜024"), (25, 0.30, "S03 · 肉丸 · 镜025")], 0.0, 0.0),
    ("03d", "fvo_03d_hero", -17.5, "每次看到我碗里只剩最后一颗肉丸，她就会笑着说：", WHITE, 0.12, 0.10,
     [(26, 0.55, "S03 · 晚餐 · 镜026"), (27, 0.45, "S03 · 晚餐 · 镜027")], 0.0, 0.0),
    ("03e", "fvo_03e_mom",  -18.5, "【妈妈】“你呀，总是把最喜欢的留到最后。”", GOLD, 0.08, 0.42,
     [(28, 1.00, "S03 · 伏笔 · 镜028")], 0.0, 0.0),

    # --- S04: 校园被欺负与回家安慰 (shots 29-35) ---
    ("04a", "fvo_04a_hero", -17.5, "可在这个人人都拼命合群的镇上，像我这种孤僻的怪胎，最容易被欺负。", WHITE, 0.20, 0.18,
     [(29, 0.25, "S04 · 校园 · 镜029"), (30, 0.30, "S04 · 校园 · 镜030"), (31, 0.23, "S04 · 校园 · 镜031"), (32, 0.22, "S04 · 校园 · 镜032")], 0.0, 0.0),
    ("04b", "fvo_04b_hero", -17.5, "每次我受了委屈、哭着跑回家，妈妈都会抱着我，指着我头顶那个数字说：", WHITE, 0.18, 0.10,
     [(33, 0.50, "S04 · 安慰 · 镜033"), (34, 0.50, "S04 · 安慰 · 镜034")], 0.0, 0.0),
    ("04c", "fvo_04c_mom",  -18.5, "【妈妈】“别理他们。再怎么样，你还有我呢，有一个就够了。”", GOLD, 0.08, 0.65,
     [(34, 0.38, "S04 · 安慰 · 镜034"), (35, 0.62, "S04 · 暗影 · 镜035")], 0.0, 0.0),

    # --- S05: 邓恩先生家中卧床自然离世 (shots 36-42) ---
    ("05a", "fvo_05a_hero", -17.5, "直到上个月，隔壁的邓恩先生在家里卧床走了。", WHITE, 0.28, 0.22,
     [(36, 0.36, "S05 · 邓恩 · 镜036"), (37, 0.34, "S05 · 邓恩 · 镜037"), (38, 0.30, "S05 · 邓恩 · 镜038")], 0.0, 0.0),
    ("05b", "fvo_05b_hero", -17.5, "他闭眼那一刻，邓恩太太头顶的数字，变成了 0。", WHITE, 0.16, 0.32,
     [(39, 0.34, "S05 · 邓恩 · 镜039"), (40, 0.40, "S05 · 归零 · 镜040"), (41, 0.26, "S05 · 归零 · 镜041")], 0.0, 0.0),
    ("05c", "fvo_05c_hero", -17.5, "她一句话也没说，只是把他抱得更紧了。", WHITE, 0.16, 0.50,
     [(42, 1.00, "S05 · 邓恩 · 镜042")], 0.0, 0.0),

    # --- S06: 空床老花镜、全镇减1与深夜黑影压境 (shots 43-52) ---
    ("06a", "fvo_06a_hero", -17.5, "到了早上，她的床空了。邓恩太太是个老好人，她真心喜欢镇上几乎每一个人。", WHITE, 0.20, 0.18,
     [(43, 0.52, "S06 · 空床 · 镜043"), (44, 0.48, "S06 · 空床 · 镜044")], 0.0, 0.0),
    ("06b", "fvo_06b_hero", -17.5, "那天早上，全镇几乎所有人的数字都减了 1——除了我。连邓恩太太都不喜欢我。", WHITE, 0.16, 0.25,
     [(45, 0.30, "S06 · 减一 · 镜045"), (46, 0.32, "S06 · 减一 · 镜046"), (47, 0.38, "S06 · 减一 · 镜047")], 0.0, 0.0),
    ("06c", "fvo_06c_hero", -17.5, "原来镇上有 14 个人只靠她的 1 活着。当晚 14 张床空了，像多米诺骨牌，第二天空了 60 张。", WHITE, 0.16, 0.25,
     [(46, 0.48, "S06 · 崩塌 · 镜046"), (48, 0.52, "S06 · 深夜 · 镜048")], 0.0, 0.0),
    ("06d", "fvo_06d_hero", -17.5, "从那晚起，每天半夜，都有个沉重的东西沿着我们这条街慢慢走着。", WHITE, 0.20, 0.22,
     [(48, 0.45, "S06 · 黑影 · 镜048"), (49, 0.55, "S06 · 黑影 · 镜049")], 0.0, 0.0),
    ("06e", "fvo_06e_hero", -18.0, "奇怪的是，我头顶明明还是 1，可它每天晚上，都会在我窗外停很久。", WHITE, 0.22, 0.72,
     [(50, 0.30, "S06 · 窗外 · 镜050"), (51, 0.30, "S06 · 窗外 · 镜051"), (52, 0.40, "S06 · 凝视 · 镜052")], 0.0, 0.0),

    # --- S07: 市政厅钟楼广场号召与真心崩塌 (shots 53-62) ---
    ("07a", "fvo_07a_hero",  -17.5, "镇子眼看就要空了。镇长坐不住了，把所有人叫到市政厅广场上，喊着：", WHITE, 0.24, 0.10,
     [(53, 0.55, "S07 · 广场 · 镜053"), (55, 0.45, "S07 · 广场 · 镜055")], 0.0, 0.0),
    ("07b", "fvo_07b_mayor", -15.5, "【镇长】“别躲在家里等死了！看着你旁边的人，试着互相喜欢吧！”", GOLD, 0.08, 0.28,
     [(54, 0.65, "S07 · 镇长 · 镜054"), (55, 0.35, "S07 · 广场 · 镜055")], 0.0, 0.0),
    ("07c", "fvo_07c_hero",  -17.5, "每个人都逼着自己盯着旁边人的眼睛，数字反而开始成片往下掉。", WHITE, 0.14, 0.14,
     [(56, 0.52, "S07 · 对视 · 镜056"), (57, 0.48, "S07 · 猜忌 · 镜057")], 0.0, 0.0),
    ("07d", "fvo_07d_hero",  -17.5, "因为当你拼命想喜欢一个人时，反而会清清楚楚地发现——你其实讨厌他。", WHITE, 0.14, 0.22,
     [(58, 0.55, "S07 · 崩塌 · 镜058"), (59, 0.45, "S07 · 恐慌 · 镜059")], 0.0, 0.0),
    ("07e", "fvo_07e_hero",  -17.5, "就一个下午，镇长亲手撕碎了这座最友善小镇的假面。害怕的人，谁也喜欢不起来。", WHITE, 0.14, 0.18,
     [(60, 0.52, "S07 · 逃散 · 镜060"), (61, 0.48, "S07 · 母子 · 镜061")], 0.0, 0.0),
    ("07f", "fvo_07f_hero",  -17.5, "我偏过头，看见妈妈头顶的 4，也掉得只剩下 1——那是我给她的 1。", WHITE, 0.14, 0.52,
     [(62, 1.00, "S07 · 剩一 · 镜062")], 0.0, 0.0),

    # --- S08: 空食堂重逢与西奥九天微光 (shots 63-72) ---
    ("08a", "fvo_08a_hero", -17.5, "广场崩塌以后，曾经拥挤的食堂彻底空了，只剩我和同班的西奥。他头顶也只剩下 1。", WHITE, 0.28, 0.14,
     [(63, 0.48, "S08 · 重逢 · 镜063"), (64, 0.52, "S08 · 西奥 · 镜064")], 0.0, 0.0),
    ("08b", "fvo_08b_theo", -17.5, "【西奥】“现在全镇都没人装友善了，反而清净。我能坐这儿吗？”", CYAN, 0.10, 0.20,
     [(65, 0.32, "S08 · 破冰 · 镜065"), (66, 0.30, "S08 · 面包 · 镜066"), (67, 0.38, "S08 · 西奥 · 镜067")], 0.0, 0.0),
    ("08c", "fvo_08c_hero", -17.5, "他说看我一个人吃饭的样子，一点都不装，让人觉得踏实。", WHITE, 0.14, 0.16,
     [(68, 0.55, "S08 · 骑车 · 镜068"), (69, 0.45, "S08 · 落叶 · 镜069")], 0.0, 0.0),
    ("08d", "fvo_08d_hero", -17.5, "有九天，我头顶的数字一直是 2。我第一次觉得，我不用只靠妈妈活着，我也可以被别人真心喜欢。", WHITE, 0.14, 0.42,
     [(70, 0.34, "S08 · 躲雨 · 镜070"), (71, 0.30, "S08 · 肉丸 · 镜071"), (72, 0.36, "S08 · 变二 · 镜072")], 0.0, 0.0),

    # --- S09: 门廊挡门、西奥痛苦委屈心碎与跌回1 (shots 73-83) ---
    ("09a", "fvo_09a_hero",      -17.5, "直到第十天傍晚，西奥带着烤好的饼干送我到家门口。", WHITE, 0.22, 0.14,
     [(73, 0.55, "S09 · 门廊 · 镜073"), (74, 0.45, "S09 · 饼干 · 镜074")], 0.0, 0.0),
    ("09b", "fvo_09b_mom_panic", -15.2, "【妈妈】“别来找我儿子了！外面天天有人消失，你离他远点！你是不是想害死我们母子俩？！”", GOLD, 0.08, 0.22,
     [(75, 0.28, "S09 · 拉门 · 镜075"), (76, 0.42, "S09 · 赶人 · 镜076"), (77, 0.30, "S09 · 攥腕 · 镜077")], 0.0, 0.0),
    ("09c", "fvo_09c_theo_hurt", -17.5, "【西奥（委屈）】“阿姨，我不是……我只是烤了饼干想送给他……”", CYAN, 0.16, 0.18,
     [(78, 1.00, "S09 · 委屈 · 镜078")], 0.0, 0.0),
    ("09d", "fvo_09d_theo_plea", -16.5, "【西奥（红眼求助）】“你跟阿姨说句话啊！我们这几天不是说好了吗？！”", CYAN, 0.10, 0.26,
     [(79, 1.00, "S09 · 求助 · 镜079")], 0.0, 0.0),
    ("09e", "fvo_09e_hero",      -17.5, "我看着妈妈发抖的肩膀和摇摇欲坠的 1，一个字都没敢说，懦弱地往后退了半步，躲进了门后。", WHITE, 0.18, 0.25,
     [(80, 1.00, "S09 · 退缩 · 镜080")], 0.0, 0.0),
    ("09f", "fvo_09f_theo_brk",  -18.0, "【西奥（心碎沙哑）】“……原来，你也跟镇上其他人一样。”", CYAN, 0.25, 0.45,
     [(81, 1.00, "S09 · 心碎 · 镜081")], 0.0, 0.0),
    ("09g", "fvo_09g_hero",      -17.5, "他把饼干盒留在台阶上，含着眼泪冲进了冷雾里。那一秒，我头顶的 2，变回了 1。", WHITE, 0.16, 0.45,
     [(82, 0.44, "S09 · 遗落 · 镜082"), (83, 0.56, "S09 · 跌一 · 镜083")], 0.0, 0.0),

    # --- S10: 客厅大决裂与深夜床边紧拥 (shots 84-93) ---
    ("10a", "fvo_10a_mom_fake",   -18.2, "【妈妈】“别难过，那些外人都靠不住。再怎么样，你还有我呢，有一个就够了。”", GOLD, 0.22, 0.18,
     [(84, 0.24, "S10 · 关门 · 镜084"), (85, 0.30, "S10 · 喘息 · 镜085"), (86, 0.46, "S10 · 假笑 · 镜086")], 0.0, 0.0),
    ("10b", "fvo_10b_hero_yell",  -14.0, "【我（嘶吼）】“够了！我不想永远只有一个！刚才他那样求我，我连替他说话都不敢！全都是你逼的！我恨你！”", WHITE, 0.10, 0.55,
     [(87, 0.22, "S10 · 甩手 · 镜087"), (88, 0.48, "S10 · 嘶吼 · 镜088"), (89, 0.30, "S10 · 僵住 · 镜089")], 0.0, 0.0),
    ("10c", "fvo_10c_hero_shock", -17.5, "话出口的那一秒，我是真心的。她头顶最后的 1，变成了 0。", WHITE, 0.25, 0.65,
     [(90, 0.55, "S10 · 血红零 · 镜090"), (91, 0.45, "S10 · 悔恨 · 镜091")], 0.0, 0.0),
    ("10d", "fvo_10d_hero_cry",   -17.5, "我整晚都在说对不起。她一句话也没说，只是把我抱得更紧了。", WHITE, 0.22, 0.72,
     [(92, 0.48, "S10 · 痛哭 · 镜092"), (93, 0.52, "S10 · 紧拥 · 镜093")], 0.0, 0.35),

    # --- S11: 清晨妈妈空床仍是1与半月空城 (shots 94-100) ---
    ("11a", "fvo_11a_hero", -17.5, "到了早上，她的床空了。我抬头看了一眼，上面还是 1。", WHITE, 0.38, 0.38,
     [(94, 0.28, "S11 · 清晨 · 镜094"), (95, 0.34, "S11 · 空床 · 镜095"), (96, 0.38, "S11 · 门框 · 镜096")], 0.25, 0.0),
    ("11b", "fvo_11b_hero", -17.5, "我突然全明白了。昨天她拼命把西奥赶走、把我锁在身边，不是因为爱我，是因为她只剩我给她的那个 1。", WHITE, 0.18, 0.22,
     [(97, 1.00, "S11 · 仍是1 · 镜097")], 0.0, 0.0),
    ("11c", "fvo_11c_hero", -17.5, "原来从我还是婴儿起，这一辈子，我自己的妈妈，从来就没喜欢过我。", WHITE, 0.16, 0.55,
     [(98, 1.00, "S11 · 冰冻 · 镜098")], 0.0, 0.0),
    ("11d", "fvo_11d_hero", -17.5, "又过了半个月，我走遍了镇上每一户人家，一个人都不剩了。可我的数字，还是写着 1。", WHITE, 0.24, 0.55,
     [(99, 0.40, "S11 · 枯叶 · 镜099"), (100, 0.60, "S11 · 空城 · 镜100")], 0.0, 0.25),

    # --- S12: 最后一颗肉丸、木椅滑开与暗影终局 (shots 101-108) ---
    ("12a", "fvo_12a_hero",     -17.5, "那天晚上，我把碗吃光，下意识留下了最后一颗肉丸。", WHITE, 0.35, 0.38,
     [(101, 0.38, "S12 · 孤灯 · 镜101"), (102, 0.34, "S12 · 肉丸 · 镜102"), (103, 0.28, "S12 · 放勺 · 镜103")], 0.20, 0.0),
    ("12b", "fvo_12b_hero",     -17.5, "然后桌子对面，我妈妈的椅子，自己往后滑开了。", WHITE, 0.22, 0.85,
     [(104, 0.45, "S12 · 椅腿 · 镜104"), (105, 0.55, "S12 · 自滑 · 镜105")], 0.0, 0.0),
    ("12c", "fvo_12c_hero",     -17.5, "我终于知道，全镇人的床都空了，为什么只有我还留在这儿。", WHITE, 0.22, 0.24,
     [(106, 0.45, "S12 · 抬头 · 镜106"), (107, 0.55, "S12 · 对面 · 镜107")], 0.0, 0.0),
    ("12d", "fvo_12d_mom_echo", -16.8, "【妈妈（回响）】“你呀，总是把最喜欢的，留到最后。”", GOLD, 0.14, 0.18,
     [(108, 1.00, "S12 · 真相 · 镜108")], 0.0, 0.0),

    ("end", None, 0.0, None, WHITE, 2.20, 0.00, [("end", 1.0, None)], 0.0, 0.35),
]


def wrap_cn(text, max_chars=26):
    if len(text) <= max_chars:
        return [text]
    mid = len(text) // 2
    best = None
    for off in range(0, 10):
        for pos in (mid + off, mid - off):
            if 0 < pos < len(text) - 1 and text[pos] in "，。！？——：；、":
                best = pos + 1
                break
        if best:
            break
    if not best:
        best = max_chars
    return [text[:best].strip(), text[best:].strip()]


def render_slide(shot_ref, badge, subtitle, sub_color, slide_idx):
    out_jpg = os.path.join(WORK, f"fslide_{slide_idx:03d}_{shot_ref}.jpg")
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
        t = "《归零》108 镜精细静态电影版 · 完"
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
    for y in range(H - 220, H):
        a = int(195 * ((y - (H - 220)) / 220.0) ** 1.35)
        od.line([(0, y), (W, y)], fill=(0, 0, 0, a))
    if badge:
        fb = get_font(22)
        bb = od.textbbox((0, 0), badge, font=fb)
        bw, bh = bb[2] - bb[0], bb[3] - bb[1]
        od.rounded_rectangle([28, 24, 28 + bw + 30, 24 + bh + 18], radius=7, fill=(12, 16, 24, 175), outline=(140, 155, 180, 100))
        od.text((43, 31), badge, font=fb, fill=(230, 236, 244, 240))
    if subtitle:
        lines = wrap_cn(subtitle, max_chars=26)
        fs = get_font(34 if len(lines) == 1 else 31)
        line_h = 44
        base_y = H - 96 if len(lines) == 1 else H - 126
        for li, line in enumerate(lines):
            sb = od.textbbox((0, 0), line, font=fs)
            sw = sb[2] - sb[0]
            tx = (W - sw) / 2
            ty = base_y + li * line_h
            od.text((tx + 2, ty + 2), line, font=fs, fill=(0, 0, 0, 220))
            od.text((tx, ty), line, font=fs, fill=sub_color)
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
    slides_tl = []   # Every visual slide segment (frame-locked)
    beat_times = {}  # beat_id -> (t0, t1)
    vo_placements = []  # (t_start, samples)
    voice_intervals = []
    cum_frames = 0
    slide_idx = 0

    # 1. S01: EXACT 24.04s original reference audio locked across 10 fine cuts!
    s01_samples = load_audio_stereo_f32(S01_WAV)
    # Match S01 loudness gently to -17.8 dB so it transitions smoothly into S02!
    s01_gain = db_to_lin(-17.8 - measure_rms_db(s01_samples))
    s01_samples = [x * s01_gain for x in s01_samples]
    s01_total_frames = int(round(((len(s01_samples) // 2) / SR) * FPS))  # ~721 frames

    s01_t0 = 0.0
    assigned_s01 = 0
    for ci, (snum, badge, dur, sub) in enumerate(S01_CUTS):
        if ci == len(S01_CUTS) - 1:
            nf = max(1, s01_total_frames - assigned_s01)
        else:
            nf = max(1, int(round(dur * FPS)))
            assigned_s01 += nf
        jpg = render_slide(snum, badge, sub, WHITE, slide_idx)
        t0 = cum_frames / FPS
        t1 = (cum_frames + nf) / FPS
        slides_tl.append({
            "slide_idx": slide_idx, "beat": "S01", "shot": snum,
            "jpg": jpg, "frames": nf, "t0": t0, "t1": t1, "dur": t1 - t0,
            "fade_in": 0.25 if ci == 0 else 0.0,
            "fade_out": 0.12 if ci == len(S01_CUTS) - 1 else 0.0,
        })
        cum_frames += nf
        slide_idx += 1
    beat_times["S01"] = (s01_t0, cum_frames / FPS)
    vo_placements.append((0.0, s01_samples))

    # 2. Title Card + S02-S12 Audio-Driven Multi-Cut Beats!
    for beat in BEATS:
        bid, vo_id, target_db, sub, sub_col, pre_pad, post_pad, cuts, fin, fout = beat
        if vo_id:
            vp = os.path.join(VO_DIR, f"{vo_id}.mp3")
            samples = load_audio_stereo_f32(vp)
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

        # Distribute beat_frames across sub-cuts by weight
        w_sum = sum(c[1] for c in cuts)
        used = 0
        for ci, (sref, wt, badge) in enumerate(cuts):
            if ci == len(cuts) - 1:
                nf = max(1, beat_frames - used)
            else:
                nf = max(1, int(round(beat_frames * (wt / w_sum))))
                used += nf
            jpg = render_slide(sref, badge, sub, sub_col, slide_idx)
            t0 = cum_frames / FPS
            t1 = (cum_frames + nf) / FPS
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
    print(f"Total 108-shot 4:3 frame-locked duration: {total_dur:.3f}s ({cum_frames} frames, {len(slides_tl)} visual cuts)")

    with open(os.path.join(WORK, "timeline_fine.json"), "w", encoding="utf-8") as f:
        json.dump({"total_dur": total_dur, "beat_times": beat_times, "slides": slides_tl}, f, indent=2, ensure_ascii=False)

    # 3. Mix Voice (+ S01 Original Audio)
    vo_buf = [0.0] * (total_samples * 2)
    for ts, samples in vo_placements:
        si = int(round(ts * SR)) * 2
        ei = min(len(vo_buf), si + len(samples))
        for i in range(ei - si):
            vo_buf[si + i] += samples[i]
    write_wav_stereo(os.path.join(WORK, "voice_master_fine.wav"), vo_buf)

    # 4. Load 6 Segmented BGMs for S02-S12 (S01 already has its exact original BGM!)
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

    # Add a clean low sub-bass cinema impact resonance right on the 《归零》 Title Card drop!
    t_title0, t_title1 = beat_times["title"]
    place_bgm("B6", t_title0, t_title0 + 1.8, track_offset=31.0, gain_db=-1.5, fade_in=0.04, fade_out=1.5)

    # S02-S04 (Cafeteria + Childhood Flashbacks + Dinner + School Bullying Comfort): BGM02 warm acoustic guitar & piano
    place_bgm("B2", beat_times["02a"][0] + 0.15, beat_times["04c"][1] - 0.10, track_offset=0.0, gain_db=-2.5, fade_in=1.2, fade_out=0.35)

    # S05-S06 (Dunn Sickbed -> Empty Bed -> Town -1 -> Night Street): BGM03 freezing dread
    # 🔥 Silence Drop #1: Beat 06e (monster stops outside window) drops to dead eerie silence!
    place_bgm("B3", beat_times["05a"][0], beat_times["06d"][1] + 0.15, track_offset=0.0, gain_db=-2.4, fade_in=0.35, fade_out=0.9)

    # S07 (Town Hall Square Collapse!): NEW BGM07 Hans-Zimmer ticking clock + rising panic orchestral strings!
    place_bgm("B7", beat_times["07a"][0], beat_times["07f"][1] - 0.20, track_offset=0.0, gain_db=-2.2, fade_in=0.35, fade_out=0.6)

    # S08 (Empty Cafeteria + Theo 9 Days of Sunlight!): BGM04 warm sunlit indie guitar!
    place_bgm("B4", beat_times["08a"][0] + 0.25, beat_times["08d"][1] - 0.15, track_offset=0.0, gain_db=-2.4, fade_in=1.0, fade_out=0.8)

    # S09-S10: BGM05 first half tense strings on porch heartbreak (09a-10a)
    # -> 🔥 Silence Drop #2: Beat 10b & 10c (Scream "我恨你" & Mom turns red 0) 100% DEAD SILENCE!
    # -> BGM05 second half (29.0s) heartbreaking solo cello swells right into Beat 10d tearful embrace!
    place_bgm("B5", beat_times["09a"][0] + 0.2, beat_times["10a"][1] - 0.35, track_offset=0.0, gain_db=-2.2, fade_in=0.5, fade_out=0.5)
    place_bgm("B5", beat_times["10d"][0], beat_times["10d"][1] + 0.10, track_offset=29.0, gain_db=-1.0, fade_in=0.35, fade_out=0.7)

    # S11-S12:
    # 🔥 Silence Drop #3: Beat 11a (Empty bed & still 1) completely dry!
    # Beat 11b-11d: BGM06 icy hollow glassy harmonics fade in under chilling revelation & empty town
    place_bgm("B6", beat_times["11b"][0] + 1.5, beat_times["11d"][1] - 0.2, track_offset=0.0, gain_db=-3.2, fade_in=2.0, fade_out=0.9)
    # 🔥 Silence Drop #4: Beat 12a & 12b (Last meatball & sliding chair) 100% DEAD SILENCE!
    # Beat 12c-12d: BGM06 crawling sub-bass shadow drone rises under monster reveal & hard-cuts on final word!
    place_bgm("B6", beat_times["12c"][0] + 0.2, beat_times["12d"][1] - 0.10, track_offset=29.0, gain_db=-0.5, fade_in=0.9, fade_out=0.08)

    # 5. Smooth VO sidechain ducking (-5.2 dB under voice)
    duck_env = [1.0] * total_samples
    duck_gain = db_to_lin(-5.2)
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

    write_wav_stereo(os.path.join(WORK, "bgm_master_fine.wav"), bgm_buf)
    mix_wav = os.path.join(WORK, "master_audio_fine.wav")
    write_wav_stereo(mix_wav, [vo_buf[i] + bgm_buf[i] for i in range(total_samples * 2)])

    # 6. Frame-locked segment encoding (4:3 1440x1080)
    seg_list = os.path.join(WORK, "segments_fine.txt")
    seg_lines = []
    for e in slides_tl:
        seg_mp4 = os.path.join(WORK, f"fseg_{e['slide_idx']:03d}.mp4")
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

    out_mp4 = os.path.join(ROOT, "guiling_fine_v1.mp4")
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
