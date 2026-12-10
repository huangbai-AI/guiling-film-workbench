#!/usr/bin/env python3
"""Update guiling-film-workbench/data.js (and symlink frames_hd -> frames_fine shots) for all 108 Fine-Cut shots + 25 assets + 7 BGMs."""
import json
import os
import shutil
import sys

ROOT = "/Users/a1/.gemini/antigravity/scratch/guiling-film-workbench"
sys.path.insert(0, ROOT)
import gen_fine_108_storyboards as gen_f
import build_guiling_fine_v1 as build_f

# Copy all 108 fine shots into assets/frames_hd/shot_001.jpg ... AND patch app.js getImgSrc to support 3-digit or 2-digit seamlessly!
# Actually app.js uses String(shotId).padStart(2, "0") -> shot_01.jpg ... shot_99.jpg, shot_100.jpg ... shot_108.jpg!
HD_DIR = os.path.join(ROOT, "assets/frames_hd")
FINE_DIR = os.path.join(ROOT, "assets/frames_fine")
for i in range(1, 109):
    src = os.path.join(FINE_DIR, f"fshot_{i:03d}.jpg")
    dst_name = f"shot_{i:02d}.jpg" if i < 100 else f"shot_{i}.jpg"
    dst = os.path.join(HD_DIR, dst_name)
    if os.path.exists(src):
        shutil.copy2(src, dst)

# Build prompt lookup for all 108 shots
new_prompts = {}
for _, items in gen_f.NEW_BATCHES:
    for f_idx, scene, refs, prompt in items:
        clean = prompt
        for k, nid in gen_f.N.items():
            clean = clean.replace(f"{{{{Node {nid}}}}}", f"@{k}")
        new_prompts[f_idx] = (scene, refs, clean)

# Also load reused prompts from Round 1 generator
import gen_round1_storyboards as gen_r1
r1_map = {}
for _, items in gen_r1.BATCHES:
    for idx, scene, refs, prompt in items:
        clean = prompt
        for k, nid in gen_r1.N.items():
            clean = clean.replace(f"{{{{Node {nid}}}}}", f"@{k}")
        r1_map[idx] = (scene, refs, clean)

SCENE_TITLES = {
    "S01": "S01｜序幕 · 小镇规则与片头《归零》（沿用24秒原声）",
    "S02": "S02｜第一幕 · 学校食堂独食与吐槽虚伪",
    "S03": "S03｜第一幕 · 婴儿童年闪回、暖灯晚餐与肉丸怪癖",
    "S04": "S04｜第一幕 · 校园被欺负与回家安慰",
    "S05": "S05｜第二幕 · 邓恩先生家中卧床自然离世（方案B留白）",
    "S06": "S06｜第二幕 · 空床老花镜、全镇减1与深夜黑影压境",
    "S07": "S07｜第二幕 · 市政厅钟楼广场号召与真心崩塌",
    "S08": "S08｜第三幕 · 空食堂重逢与西奥九天微光",
    "S09": "S09｜第三幕 · 门廊挡门、西奥心碎委屈与跌回「1」",
    "S10": "S10｜第四幕 · 客厅大决裂与深夜床边紧拥",
    "S11": "S11｜终幕 · 清晨妈妈空床仍是「1」与半月空城",
    "S12": "S12｜终幕 · 最后一颗肉丸、木椅滑开与暗影终局",
}

# Map each shot 1..108 to its subtitle & badge from S01_CUTS + BEATS
shot_meta = {}
for snum, badge, dur, sub in build_f.S01_CUTS:
    shot_meta[snum] = ("S01", badge, sub, round(dur, 1))

for beat in build_f.BEATS:
    bid, vo_id, _, sub, _, _, _, cuts, _, _ = beat
    if not vo_id:
        continue
    sc_code = "S" + bid[:2]
    for sref, wt, badge in cuts:
        if isinstance(sref, int) and sref not in shot_meta:
            shot_meta[sref] = (sc_code, badge, sub, max(2, round(3.0)))

RED_SHOTS = {6, 40, 41, 42, 46, 58, 59, 90, 92, 93, 108}
EMPTY_SHOTS = {8, 9, 31, 38, 43, 44, 48, 49, 69, 82, 84, 94, 95, 99, 102, 104, 105}

shots = []
for i in range(1, 109):
    sc_code, badge, sub, dur = shot_meta.get(i, ("S01", f"镜{i:03d}", "", 3))
    if i in new_prompts:
        _, refs, clean_p = new_prompts[i]
    elif i in gen_f.REUSE_MAP and gen_f.REUSE_MAP[i] in r1_map:
        _, refs, clean_p = r1_map[gen_f.REUSE_MAP[i]]
    else:
        refs, clean_p = ["C01"], sub
    tail = clean_p.split("刺眼猩红色）。")[-1].split("刺眼暗红色）。")[-1].strip()
    shots.append({
        "id": i,
        "act": SCENE_TITLES[sc_code],
        "duration": int(round(dur)),
        "numberBadge": badge,
        "badgeType": "red" if i in RED_SHOTS else ("empty" if i in EMPTY_SHOTS else "white"),
        "desc": tail[:100] + ("…" if len(tail) > 100 else ""),
        "line": sub,
        "assets": [f"@{r}" for r in refs],
        "prompt": clean_p,
    })

default_cuts = {
    "10":  {"title": "切分点 1｜S01 序幕结束（24s 原声）→ 砸出黑底片头《归零》", "reason": "严格贴合原版 24 秒原声，片名处彻底断开怪诞拨弦配乐。", "transition": "少年回头说完“1” → 砸出《归零》片头 → 切入食堂木吉他", "assets": ["@C01", "@C03", "@SC01", "@SC02"]},
    "17":  {"title": "切分点 2｜S02 食堂独食吐槽虚伪结束 → 切入童年闪回与暖灯晚餐", "reason": "一场一场景（SC03 → 童年回忆/SC04），冷食堂切暖家。", "transition": "低头独食 → 柔和切入婴儿怀抱温暖闪回", "assets": ["@C01", "@SC03"]},
    "28":  {"title": "切分点 3｜S03 暖灯晚餐与肉丸伏笔结束 → 切入校园被欺负", "reason": "极致母爱铺垫与微瞟伏笔闭环，转切阴冷学校走廊。", "transition": "妈妈轻笑微瞟头顶 → 硬切阴冷校园储物柜走廊", "assets": ["@C01", "@C02", "@SC04", "@P01"]},
    "35":  {"title": "切分点 4｜S04 校园委屈安慰＋窗外暗影伏笔结束 → 切入邓恩家卧床离世", "reason": "第一幕温暖防线彻底立住，切入第二幕死亡导火索。", "transition": "母子温暖同框＋窗外暗影 → 切邓恩家安静病床卧室", "assets": ["@C01", "@C02", "@SC12", "@SC04"]},
    "42":  {"title": "切分点 5｜S05 邓恩先生卧床离世、太太归零结束 → 切入次日清晨空床与全镇减1", "reason": "邓恩卧室独立成场（≤25s），空间纯粹、留白给观众细思。", "transition": "红0紧抱老伴缓拉 → 切清晨床头柜老花镜特写", "assets": ["@C05", "@C06", "@SC13"]},
    "52":  {"title": "切分点 6｜S06 全镇减1与深夜黑影窗外凝视结束 → 切入市政厅广场号召", "reason": "深夜窒息静音卡点结束，静极切动进入白昼市政厅广场。", "transition": "窗外两米黑影静音凝视 → 硬切阴云下市政厅钟楼广场", "assets": ["@C01", "@SC13", "@SC01", "@SC06", "@SC07", "@P02"]},
    "62":  {"title": "切分点 7｜S07 市政厅真心崩塌、妈妈掉成1结束 → 切入空食堂重逢西奥", "reason": "广场群戏大场面独立成场，黄昏恐慌骤收切入空荡食堂。", "transition": "惊愕发现妈妈头顶仅剩1 → 骤收弦乐切入空旷大窗食堂", "assets": ["@C01", "@C02", "@C07", "@SC14"]},
    "72":  {"title": "切分点 8｜S08 西奥九天微光（跳成2）结束 → 切入第十天黄昏门廊冲突", "reason": "全片最明亮温暖的一段少年友谊闭环，下场转入薄雾危机。", "transition": "两人同步亮起2微笑 → 切第十天黄昏薄雾门廊", "assets": ["@C01", "@C04", "@SC03", "@SC08", "@SC05", "@P01"]},
    "83":  {"title": "切分点 9｜S09 门廊挡门、西奥心碎抹泪与跌回1结束 → 切入昏暗客厅爆发", "reason": "室外薄雾门廊（SC09）切室内客厅（SC10），痛感无缝引爆决裂。", "transition": "西奥抹泪冲进冷雾、我跌回1 → 防盗门砰关上进昏暗客厅", "assets": ["@C01", "@C02", "@C04", "@SC09", "@P03"]},
    "93":  {"title": "切分点 10｜S10 客厅嘶吼变红0与深夜紧拥结束 → 切入次日清晨妈妈空床反转", "reason": "全片最强情绪夜戏独立成场，留黑场引爆次日黎明大翻盘。", "transition": "红0紧拥悲怆大提琴渐隐 → 清晨惨白门框空床", "assets": ["@C01", "@C02", "@SC10", "@SC07"]},
    "100": {"title": "切分点 11｜S11 反转仍是1与半月空城结束 → 切入深夜厨房终局真相", "reason": "室外死寂空城切深夜孤灯厨房，进入100%静音终局。", "transition": "空城正中唯独亮黄1远景 → 切深夜孤灯最后一颗小肉丸", "assets": ["@C01", "@SC11", "@SC08"]},
}

assets_list = [
    {"name": "@C01 主角「我」（14岁挺拔少年版黄白）", "file": "assets/char_scene/C01_hero_14yo.png", "desc": "2K 定稿｜清瘦挺拔 14 岁少年；头顶始终亮黄色“1”（或“2”）。"},
    {"name": "@C02 妈妈（48岁温婉东亚母亲）", "file": "assets/char_scene/C02_mom_48yo.png", "desc": "2K 定稿｜鬓角夹白发低挽发髻；头顶冷白“4”→“1”→红“0”。"},
    {"name": "@C03 归零风衣中年男", "file": "assets/char_scene/C03_zero_man.png", "desc": "2K 定稿｜S01 序幕公交站当街归零的浅灰风衣男。"},
    {"name": "@C04 西奥（14岁同班少年）", "file": "assets/char_scene/C04_theo_14yo.png", "desc": "2K 已验收｜栗棕卷发、砖红毛衣；已补标准中性灰遮脸蒙版。"},
    {"name": "@C05 邓恩先生（70岁老邻居）", "file": "assets/char_scene/C05_mr_dunn_70yo.png", "desc": "2K 已验收｜S05 家中卧室病床安详自然离世。"},
    {"name": "@C06 邓恩太太（68岁老邻居）", "file": "assets/char_scene/C06_mrs_dunn_70yo.png", "desc": "2K 已验收｜S05 抱紧老伴瞬间归零；已补标准遮脸蒙版。"},
    {"name": "@C07 小镇镇长（52岁西装中年男）", "file": "assets/char_scene/C07_mayor_50yo.png", "desc": "2K 新增验收｜S07 市政厅钟楼广场号召互相喜欢。"},
    {"name": "@SC01 阴天小镇主街与公交站", "file": "assets/char_scene/SC01_town_street_busstop.jpg", "desc": "已有定稿｜S01 与 S06 街道主场景。"},
    {"name": "@SC02 清晨冷灰蓝凌乱空床卧室", "file": "assets/char_scene/SC02_morning_empty_bed.png", "desc": "已有定稿｜S01 序幕空床与黑影主场景。"},
    {"name": "@SC03 复古大窗学校食堂", "file": "assets/char_scene/SC03_school_cafeteria.jpg", "desc": "已有定稿｜S02 吐槽虚伪与 S08 重逢西奥主场景。"},
    {"name": "@SC04 家中暖灯木桌厨房餐厅（干净空桌）", "file": "assets/char_scene/SC04_home_dining_clean.png", "desc": "4:3 2K 已验收｜S03 晚餐、S04 安慰与 S12 终局主场景。"},
    {"name": "@SC05 小镇木屋邻里街景与屋檐", "file": "assets/char_scene/SC05_neighbor_houses_curtain.png", "desc": "4:3 2K 已验收｜S08 雨天屋檐躲雨主场景。"},
    {"name": "@SC06 深夜路灯死寂空街（俯拍）", "file": "assets/char_scene/SC06_night_street_overhead.png", "desc": "4:3 2K 已验收｜S06 两米黑影缓行主场景。"},
    {"name": "@SC07 深夜冷蓝卧室与白纱大窗", "file": "assets/char_scene/SC07_bedroom_night_window.jpg", "desc": "已有定稿｜S06 窗外凝视与 S10 床边紧拥主场景。"},
    {"name": "@SC08 深秋落叶小镇长街全景", "file": "assets/char_scene/SC08_autumn_long_street.png", "desc": "4:3 2K 已验收｜S08 骑车与 S11 空城主场景。"},
    {"name": "@SC09 我家白色木屋门廊与防盗门", "file": "assets/char_scene/SC09_home_porch_dusk.png", "desc": "4:3 2K 已验收｜S09 西奥心碎冲突主场景。"},
    {"name": "@SC10 家中昏暗客厅与玄关门内侧", "file": "assets/char_scene/SC10_dim_living_room.png", "desc": "4:3 2K 已验收｜S10 客厅爆发嘶吼主场景。"},
    {"name": "@SC11 妈妈卧室门框视角（清晨空床）", "file": "assets/char_scene/SC11_mom_empty_bed_doorway.png", "desc": "4:3 2K 已验收｜S11 清晨反转主场景。"},
    {"name": "@SC12 复古中学走廊与灰绿储物柜", "file": "assets/char_scene/SC12_school_hallway_lockers.png", "desc": "4:3 2K 新增验收｜S04 校园被同学撞倒欺负主场景。"},
    {"name": "@SC13 邓恩家卧室病床（自然离世）", "file": "assets/char_scene/SC13_dunn_bedroom_sickbed.png", "desc": "4:3 2K 新增验收｜S05 邓恩先生卧床离世主场景。"},
    {"name": "@SC14 红砖白柱市政厅钟楼广场", "file": "assets/char_scene/SC14_townhall_square.png", "desc": "4:3 2K 新增验收｜S07 镇长号召与集体崩塌主场景。"},
    {"name": "@P01 带汤小巧家常肉丸汤碗", "file": "assets/props/P01_soup_bowl_small_meatball.png", "desc": "4:3 2K 已验收｜3cm 乒乓球大小带汤小肉丸＋银勺。"},
    {"name": "@P02 邓恩太太细框老花镜", "file": "assets/props/P02_mrs_dunn_glasses.png", "desc": "4:3 2K 已验收｜S06 清晨床头柜遗物特写。"},
    {"name": "@P03 牛皮纸烤饼干小盒", "file": "assets/props/P03_kraft_cookie_box.png", "desc": "4:3 2K 已验收｜S09 西奥烤给男主的饼干盒。"},
    {"name": "@P04 老式实木餐椅腿与旧木地板", "file": "assets/props/P04_wooden_chair_floor_legs.png", "desc": "4:3 2K 已验收｜S12 无人滑开贴地特写。"},
]

data = {
    "meta": {
        "title": "《归零》",
        "subtitle": "4:3 复古电影画幅｜108 镜最终精细版 · 12 场自然切分 · 原声开头＋6 段定制配乐审片台",
        "logoText": "1",
        "totalShots": 108,
        "maxClipSeconds": 45,
        "demoVideo": "guiling_fine_v1.mp4",
        "globalPromptHeader": "【全局设定】4:3 复古电影画幅，{seconds} 秒，35mm 电影胶片实拍质感。主角头顶始终亮黄色“1”（或“2”），妈妈与镇民冷白色，归零刺眼猩红色“0”。开启原生声音生成：仅生成纯净中文旁白、角色同期对白与环境动作音效，全程无背景音乐（后期统一铺设分段定制配乐）。严禁归零角色当街消失，无字幕水印。"
    },
    "assetsList": assets_list,
    "defaultCuts": default_cuts,
    "shots": shots,
    "bgmPlan": {
        "corePrinciple": "S01（0–24s）直接沿用你认可的 24 秒原片完整原声（含怪诞轻快拨弦与原版旁白）；S02–S12 匹配 6 首分段定制纯器乐配乐（含全新市政厅滴答恐慌交响脉冲），说话时自动顺滑压低配乐，并在 4 处惊悚高潮彻底静音留白。",
        "tracks": [
            {"id": "s01_orig", "name": "S01 原声轨｜24秒参考样片原始音轨（原版怪诞拨弦＋原声旁白）", "file": "assets/vo/s01_ref_original_24s.wav", "bpm": "原版", "instruments": "原片怪诞拨弦＋原声旁白＋窗外重音", "usage": "直接用于 S01 镜 001–010，100% 保留你最满意的开头质感。"},
            {"id": "bgm_02", "name": "BGM 02｜暖灯与童年木吉他（60秒）", "file": "assets/bgm/bgm_02_warm_home.mp3", "bpm": "74 BPM", "instruments": "复古指弹木吉他 + 柔和毡音钢琴", "usage": "专配 S02 食堂吐槽、S03 童年闪回与晚餐肉丸、S04 委屈安慰。"},
            {"id": "bgm_03", "name": "BGM 03｜邓恩离世与多米诺寒潮（60秒）", "file": "assets/bgm/bgm_03_domino_dread.mp3", "bpm": "64 BPM", "instruments": "冰冷大提琴长弓 + 缓慢心跳低频", "usage": "专配 S05 卧床离世与 S06 全镇减1（镜 052 窗外黑影凝视抽空留白）。"},
            {"id": "bgm_07", "name": "BGM 07｜市政厅广场滴答恐慌交响（60秒·新增）", "file": "assets/bgm/bgm_07_townhall_collapse.mp3", "bpm": "94 BPM", "instruments": "紧迫滴答时钟脉冲 + 层层爬升失谐弦乐交响", "usage": "专配 S07 市政厅镇长号召、对视炸红0、黄昏逃散与妈妈掉成1！"},
            {"id": "bgm_04", "name": "BGM 04｜西奥九天微光少年原声（60秒）", "file": "assets/bgm/bgm_04_nine_days_light.mp3", "bpm": "102 BPM", "instruments": "明亮指弹木吉他 + 轻柔刷鼓 + 舒展弦乐", "usage": "专配 S08 空食堂重逢、空街骑车、屋檐躲雨与夹肉丸跳成2。"},
            {"id": "bgm_05", "name": "BGM 05｜门廊心碎与悲怆独奏大提琴（60秒）", "file": "assets/bgm/bgm_05_porch_tragic_cello.mp3", "bpm": "62 BPM", "instruments": "前半急促紧绷弦乐 → 后半催泪悲怆独奏大提琴", "usage": "前半配 S09 门廊赶人与西奥心碎；S10 嘶吼红0绝对静音后，后半悲怆大提琴涌入深夜紧拥。"},
            {"id": "bgm_06", "name": "BGM 06｜空城极寒与暗影终局（60秒）", "file": "assets/bgm/bgm_06_empty_town_finale.mp3", "bpm": "50 BPM", "instruments": "极寒玻璃感高音泛音 → 贴耳次声波暗影共鸣", "usage": "S11 清晨仍是1干声后渐入空城极寒；S12 留肉丸与木椅滑开100%绝对静音，怪物端坐低频贴耳升起至尾字硬切黑。"},
        ],
        "options": [
            {"id": "option_fine_7", "recommended": True, "title": "24秒原声开头 ＋ 6 首分段电影配乐 ＋ 4 处绝对静音卡点（已合入 108 镜精细静态电影版）", "summary": "从怪诞轻快 → 温暖童年 → 寒潮压顶 → 广场交响崩塌 → 九天阳光 → 门廊心碎与悲怆独奏 → 空城极寒与静音终局，情绪曲线完整拉满。"}
        ],
        "timelineCues": [
            {"segment": "S01（镜 001–010 ＋ 片头《归零》）", "music": "直接沿用 24s 原片音轨 ＋ 片头低频重击", "dropCue": "24.04s 少年回头说完“1”砸出《归零》片头彻底切断。"},
            {"segment": "S02–S04（镜 011–035）", "music": "BGM 02 温暖孤寂木吉他与钢琴", "dropCue": "童年闪回与妈妈留肉丸处最暖，结尾窗外暗影轻沉低音。"},
            {"segment": "S05–S06（镜 036–052）", "music": "BGM 03 冰冷大提琴与心跳脉冲", "dropCue": "🔥 静音卡点 1：镜 052 深夜窗外黑影停住凝视抽空旋律！"},
            {"segment": "S07（镜 053–062）", "music": "BGM 07 市政厅滴答时钟与爬升交响", "dropCue": "镇长喊话起滴答，对视齐掉红0交响推顶，妈妈掉成1后骤收。"},
            {"segment": "S08（镜 063–072）", "music": "BGM 04 九天微光明亮少年原声", "dropCue": "全片最明亮轻松的阳光呼吸。"},
            {"segment": "S09–S10（镜 073–093）", "music": "BGM 05 前半紧绷弦乐 → 后半悲怆大提琴", "dropCue": "🔥 静音卡点 2：镜 088–091 嘶吼“我恨你”与妈妈变红0绝对静音，镜 092–093 紧拥时悲怆独奏大提琴猛然涌入！"},
            {"segment": "S11–S12（镜 094–108）", "music": "BGM 06 空城极寒泛音 → 终局暗影次声波", "dropCue": "🔥 静音卡点 3 & 4：镜 094–096 清晨空床干声直击；镜 101–105 留肉丸与木椅滑开100%绝对静音，镜 108 妈妈回响尾字硬切纯黑！"},
        ]
    }
}

out_js = os.path.join(ROOT, "data.js")
with open(out_js, "w", encoding="utf-8") as f:
    f.write("// Auto-generated 《归零》 108-Shot Fine-Cut Edition Workbench Data\nwindow.STORYBOARD_DATA = ")
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write(";\n")
print("UPDATED FINE WORKBENCH ->", out_js, f"({len(shots)} shots, {len(assets_list)} assets, {len(default_cuts)} cuts)")
