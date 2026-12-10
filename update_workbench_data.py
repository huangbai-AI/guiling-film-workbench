#!/usr/bin/env python3
"""Update guiling-film-workbench/data.js with all 41 Round 1 rough-cut shots, 12 scene cuts, 21 assets, 6 BGMs, and demo video link."""
import json
import os
import sys

ROOT = "/Users/a1/.gemini/antigravity/scratch/guiling-film-workbench"
sys.path.insert(0, ROOT)
import gen_round1_storyboards as gen_sb
import build_guiling_rough_v1 as build_v1

# Build shots array directly from our canonical 41-frame list & PLAN
plan_by_shot = {item[2]: item for item in build_v1.PLAN if item[2] is not None}

SCENE_TITLES = {
    "S01": "S01｜序幕 · 小镇规则与片头《归零》",
    "S02": "S02｜第一幕 · 学校复古食堂独食",
    "S03": "S03｜第一幕 · 暖灯晚餐与肉丸伏笔",
    "S04": "S04｜第二幕 · 公交站邓恩夫妇归零",
    "S05": "S05｜第二幕 · 全镇减1与连锁崩塌",
    "S06": "S06｜第二幕 · 深夜空街与窗外凝视",
    "S07": "S07｜第三幕 · 空食堂重逢与变「2」",
    "S08": "S08｜第三幕 · 空街骑车的九天微光",
    "S09": "S09｜第三幕 · 门廊赶人与跌回「1」",
    "S10": "S10｜第四幕 · 客厅决裂与深夜紧拥",
    "S11": "S11｜终幕 · 清晨空床与半月空城",
    "S12": "S12｜终幕 · 最后一颗肉丸与终局真相",
}

BADGE_TYPE = {
    3: "red", 13: "red", 14: "red", 16: "red", 33: "red", 34: "red", 41: "red",
    4: "empty", 15: "empty", 19: "empty", 35: "empty", 39: "empty",
}

shots = []
for _, items in gen_sb.BATCHES:
    for idx, scene, refs, prompt in items:
        p = plan_by_shot[idx]
        sub = p[5] or ""
        # Estimate rough duration ~4-7s per rough frame
        est_dur = max(3, min(10, round(len(sub) / 4.8) + 1))
        # Clean prompt display without internal {{Node ...}} IDs
        clean_prompt = prompt
        for k, nid in gen_sb.N.items():
            clean_prompt = clean_prompt.replace(f"{{{{Node {nid}}}}}", f"@{k}")
        shots.append({
            "id": idx,
            "act": SCENE_TITLES[scene],
            "duration": est_dur,
            "numberBadge": p[1],
            "badgeType": BADGE_TYPE.get(idx, "white"),
            "desc": clean_prompt.split("头顶空气中")[0][-10:] if False else (clean_prompt.split("。")[2] if len(clean_prompt.split("。")) > 2 else sub),
            "line": sub,
            "assets": [f"@{r}" for r in refs],
            "prompt": clean_prompt,
        })

# Fix desc nicely from actual scene description sentence (after STYLE)
for s in shots:
    tail = s["prompt"].split("刺眼暗红色）。")[-1].strip()
    s["desc"] = tail[:95] + ("…" if len(tail) > 95 else "")

default_cuts = {
    "5":  {"title": "切分点 1｜S01 序幕结束 → 砸出黑底片头《归零》（停顿3秒）", "reason": "按场次切分（S01 约 26s ≤45s），片名处彻底断开怪诞拨弦配乐。", "transition": "少年回头说完“1” → 重击砸出黑底《归零》 → 切入食堂暖吉他", "assets": ["@C01", "@C03", "@SC01", "@SC02"]},
    "7":  {"title": "切分点 2｜S02 学校食堂独食结束 → 切入家中暖灯晚餐", "reason": "一场一场景（SC03 → SC04），白昼冷食堂转夜晚暖灯厨房。", "transition": "少年望窗外 → 硬切家中暖黄吊灯", "assets": ["@C01", "@SC03"]},
    "11": {"title": "切分点 3｜S03 暖灯晚餐伏笔闭环 → 切入公交站邓恩夫妇意外", "reason": "第一幕温情假象完成，下一场冷暖强反差切回阴天公交站。", "transition": "母子同框＋窗外暗影定格 → 硬切阴冷公交站", "assets": ["@C01", "@C02", "@SC04", "@P01"]},
    "14": {"title": "切分点 4｜S04 公交站邓恩夫妇归零结束 → 切入次日清晨空床与全镇崩塌", "reason": "邓恩夫妇核心戏独立成场（≤30s），避免与多场景崩塌混在一起。", "transition": "邓恩太太抱紧老伴缓拉 → 切清晨老花镜特写", "assets": ["@C05", "@C06", "@SC01"]},
    "18": {"title": "切分点 5｜S05 白昼连锁崩塌结束 → 切入深夜黑影压境", "reason": "日夜大转折，白昼妈妈掉到1后断开，进入纯幽蓝深夜场。", "transition": "妈妈脸色发白头顶剩1 → 渐暗切深夜路灯空街", "assets": ["@C01", "@C02", "@SC02", "@SC05", "@P02"]},
    "21": {"title": "切分点 6｜S06 深夜窗外黑影凝视结束 → 切入空食堂重逢西奥", "reason": "极暗惊悚夜景独立成场，下一场静极切明进入空食堂。", "transition": "窗外两米黑影静音定格 → 切明亮空食堂", "assets": ["@C01", "@SC06", "@SC07"]},
    "24": {"title": "切分点 7｜S07 空食堂重逢跳成「2」结束 → 切入深秋空街骑车", "reason": "室内食堂（SC03）切室外深秋长街（SC08）。", "transition": "两人头顶同步跳成2 → 切车轮碾过秋叶", "assets": ["@C01", "@C04", "@SC03", "@P01"]},
    "26": {"title": "切分点 8｜S08 九天微光结束 → 切入第十天傍晚家门廊冲突", "reason": "全片最温暖段落收束，切黄昏薄雾门廊转入危机。", "transition": "夕阳微笑定格 → 切薄雾门廊递饼干盒", "assets": ["@C01", "@C04", "@SC08"]},
    "30": {"title": "切分点 9｜S09 门廊赶人与跌回「1」结束 → 切入昏暗客厅爆发", "reason": "室外门廊（SC09）切室内客厅（SC10），情绪无缝引爆。", "transition": "西奥背影入雾、我跌回1 → 防盗门砰关上进客厅", "assets": ["@C01", "@C02", "@C04", "@SC09", "@P03"]},
    "34": {"title": "切分点 10｜S10 客厅嘶吼与深夜紧拥结束 → 切入次日清晨妈妈空床反转", "reason": "全片最强情绪夜戏独立成场，留 0.4s 黑场引爆次日黎明大反转。", "transition": "红0紧拥渐隐黑场 → 惨白清晨门框空床", "assets": ["@C01", "@C02", "@SC10", "@SC07"]},
    "37": {"title": "切分点 11｜S11 反转与半月空城结束 → 切入终局深夜厨房最后一颗肉丸", "reason": "室外空城（SC08）切极暗深夜厨房（SC04），进入100%静音终局。", "transition": "空城唯独亮黄1远景 → 切深夜孤灯汤碗", "assets": ["@C01", "@SC11", "@SC08"]},
}

# Read existing assetsList from current data.js by running node or regex-free python? Just reuse explicit list!
assets_list = [
    {"name": "@C01 主角「我」（14岁挺拔少年版黄白）", "file": "assets/char_scene/C01_hero_14yo.png", "desc": "已有定稿｜清瘦挺拔 14 岁少年、黑框眼镜、深藏青夹克灰卫衣；头顶始终亮黄色“1”。"},
    {"name": "@C02 妈妈（48岁温婉东亚母亲）", "file": "assets/char_scene/C02_mom_48yo.png", "desc": "已有定稿｜鬓角夹白发低挽发髻、米白针织开衫配浅灰围裙；头顶冷白“4”→“1”→红“0”。"},
    {"name": "@C03 归零风衣中年男", "file": "assets/char_scene/C03_zero_man.png", "desc": "已有定稿｜S01 序幕公交站牌下当街闪红归零的浅灰风衣中年男。"},
    {"name": "@C04 西奥（14岁同班少年）", "file": "assets/char_scene/C04_theo_14yo.png", "desc": "2K 已验收｜栗棕短卷发、砖红麻花毛衣；已补标准中性灰遮脸蒙版。"},
    {"name": "@C05 邓恩先生（70岁老邻居）", "file": "assets/char_scene/C05_mr_dunn_70yo.png", "desc": "2K 已验收｜深棕报童帽＋驼棕呢大衣；S04 公交站倒下。"},
    {"name": "@C06 邓恩太太（68岁老邻居）", "file": "assets/char_scene/C06_mrs_dunn_70yo.png", "desc": "2K 已验收｜银白微卷短发、细金丝老花镜、淡紫开衫；已补标准遮脸蒙版。"},
    {"name": "@SC01 阴天小镇主街与复古绿公交站", "file": "assets/char_scene/SC01_town_street_busstop.jpg", "desc": "已有定稿｜S01 与 S04 主场景。"},
    {"name": "@SC02 清晨冷灰蓝凌乱空床卧室", "file": "assets/char_scene/SC02_morning_empty_bed.png", "desc": "已有定稿｜S01 与 S05 空床主场景。"},
    {"name": "@SC03 复古大窗学校食堂", "file": "assets/char_scene/SC03_school_cafeteria.jpg", "desc": "已有定稿｜S02 与 S07 食堂主场景。"},
    {"name": "@SC04 家中暖灯木桌厨房餐厅（干净空桌）", "file": "assets/char_scene/SC04_home_dining_clean.png", "desc": "4:3 2K 已验收｜S03 与 S12 餐桌主场景。"},
    {"name": "@SC05 小镇木屋邻里街景与临街窗户", "file": "assets/char_scene/SC05_neighbor_houses_curtain.png", "desc": "4:3 2K 已验收｜S05 拉窗帘与邻里躲避主场景。"},
    {"name": "@SC06 深夜路灯死寂空街（俯拍）", "file": "assets/char_scene/SC06_night_street_overhead.png", "desc": "4:3 2K 已验收｜S06 深夜黑影缓行主场景。"},
    {"name": "@SC07 深夜冷蓝卧室与白纱大窗", "file": "assets/char_scene/SC07_bedroom_night_window.jpg", "desc": "已有定稿｜S06 窗外凝视与 S10 床边紧拥主场景。"},
    {"name": "@SC08 深秋落叶小镇长街全景", "file": "assets/char_scene/SC08_autumn_long_street.png", "desc": "4:3 2K 已验收｜S08 骑车与 S11 空城主场景。"},
    {"name": "@SC09 我家白色木屋门廊与防盗门", "file": "assets/char_scene/SC09_home_porch_dusk.png", "desc": "4:3 2K 已验收｜S09 门廊冲突主场景。"},
    {"name": "@SC10 家中昏暗客厅与玄关门内侧", "file": "assets/char_scene/SC10_dim_living_room.png", "desc": "4:3 2K 已验收｜S10 客厅决裂主场景。"},
    {"name": "@SC11 妈妈卧室门框视角（清晨空床）", "file": "assets/char_scene/SC11_mom_empty_bed_doorway.png", "desc": "4:3 2K 已验收｜S11 清晨反转主场景。"},
    {"name": "@P01 带汤小巧家常肉丸汤碗", "file": "assets/props/P01_soup_bowl_small_meatball.png", "desc": "4:3 2K 已验收｜3cm 乒乓球大小带汤小肉丸＋银勺。"},
    {"name": "@P02 邓恩太太细框老花镜", "file": "assets/props/P02_mrs_dunn_glasses.png", "desc": "4:3 2K 已验收｜S05 清晨床头柜遗物特写。"},
    {"name": "@P03 牛皮纸烤饼干小盒", "file": "assets/props/P03_kraft_cookie_box.png", "desc": "4:3 2K 已验收｜S09 西奥送给男主的手工饼干盒。"},
    {"name": "@P04 老式实木餐椅腿与旧木地板", "file": "assets/props/P04_wooden_chair_floor_legs.png", "desc": "4:3 2K 已验收｜S12 无人滑开贴地特写。"},
]

data = {
    "meta": {
        "title": "《归零》",
        "subtitle": "4:3 复古电影画幅｜第一轮 41 镜粗分镜 · 12 场自然切分 · 6 首定制配乐审片台",
        "logoText": "1",
        "totalShots": 41,
        "maxClipSeconds": 45,
        "demoVideo": "guiling_rough_v1.mp4",
        "globalPromptHeader": "【全局设定】4:3 复古电影画幅，{seconds} 秒，35mm 电影胶片实拍质感。主角头顶始终亮黄色“1”（或“2”），妈妈与路人冷白色，归零刺眼暗红色“0”。开启原生声音生成：仅生成纯净中文旁白、角色同期对白与环境动作音效，全程无背景音乐（后期铺设 6 段定制配乐）。严禁归零角色当街消失，无字幕水印。"
    },
    "assetsList": assets_list,
    "defaultCuts": default_cuts,
    "shots": shots,
    "bgmPlan": {
        "corePrinciple": "全片 6 首独立定制纯器乐配乐（开头严对齐参考样片的怪诞拨弦质感），说话时自动顺滑压低配乐、停顿处浮起，并在 4 个关键惊悚转折点做彻底静音留白；这 6 首配乐既用于本轮粗剪静态电影版，也直接沿用到最终正式成片。",
        "tracks": [
            {"id": "bgm_01", "name": "BGM 01｜怪诞友善拨弦序幕（对标开头参考曲 · 60秒）", "file": "assets/bgm/bgm_01_quirky_town.mp3", "bpm": "96 BPM", "instruments": "清脆大提琴拨弦（Pizzicato）+ 诡异轻巧木琴与高音钢琴跳音", "usage": "专配 S01 序幕与片头《归零》前，表面轻快友善却暗藏黑色童话寒意。"},
            {"id": "bgm_02", "name": "BGM 02｜暖灯与孤寂木吉他（60秒）", "file": "assets/bgm/bgm_02_warm_home.mp3", "bpm": "74 BPM", "instruments": "复古指弹原声木吉他 + 柔和毡音钢琴 + 极轻暗部大提琴", "usage": "专配 S02 食堂独食与 S03 家中暖灯晚餐，营造脆弱的家常暖意。"},
            {"id": "bgm_03", "name": "BGM 03｜多米诺骨牌寒潮（60秒）", "file": "assets/bgm/bgm_03_domino_dread.mp3", "bpm": "64 BPM", "instruments": "冰冷大提琴长弓 + 缓慢心跳低频脉冲 + 失谐高音弦乐泛音", "usage": "专配 S04 邓恩归零、S05 全镇崩塌与 S06 深夜空街（窗外凝视处抽空留白）。"},
            {"id": "bgm_04", "name": "BGM 04｜九天微光少年原声（60秒）", "file": "assets/bgm/bgm_04_nine_days_light.mp3", "bpm": "102 BPM", "instruments": "温暖明亮指弹木吉他 + 轻柔刷鼓 + 舒展弦乐微光", "usage": "专配 S07 空食堂跳2与 S08 深秋骑车，全片唯一一段真正发自内心的轻快阳光。"},
            {"id": "bgm_05", "name": "BGM 05｜门廊失控与悲怆独奏大提琴（60秒）", "file": "assets/bgm/bgm_05_porch_tragic_cello.mp3", "bpm": "62 BPM", "instruments": "前半段紧绷急促弦乐脉冲 → 后半段撕心裂肺悲怆独奏大提琴", "usage": "前半配 S09 门廊赶人；S10 嘶吼变红0绝对静音后，后半悲怆大提琴涌入深夜紧拥。"},
            {"id": "bgm_06", "name": "BGM 06｜空城极寒与暗影终局（60秒）", "file": "assets/bgm/bgm_06_empty_town_finale.mp3", "bpm": "50 BPM", "instruments": "极寒稀疏高音玻璃感泛音 → 贴耳次声波暗影共鸣", "usage": "前半配 S11 空城；S12 留肉丸与木椅滑开绝对静音后，后半暗影低频升起至尾字硬切黑。"},
        ],
        "options": [
            {"id": "option_6_seg", "recommended": True, "title": "6 段式电影情绪主题配乐 ＋ 4 处窒息静音卡点（已混入本轮粗剪静态电影版）", "summary": "每幕情绪分明，开头复刻怪诞拨弦，中段冷暖强反差，高潮与终局用绝对静音拉满鸡皮疙瘩。"}
        ],
        "timelineCues": [
            {"segment": "S01（镜 01–05 ＋ 片头《归零》）", "music": "BGM 01 怪诞拨弦（镜 04 空床黑影叠入低频压迫）", "dropCue": "风衣男红 0 骤停 → 回头“1”拨弦回归 → 砸出《归零》片名彻底切断。"},
            {"segment": "S02–S03（镜 06–11）", "music": "BGM 02 暖灯孤寂木吉他与钢琴", "dropCue": "妈妈留肉丸与安慰时最暖，给结尾反转做足落差。"},
            {"segment": "S04–S06（镜 12–21）", "music": "BGM 03 多米诺寒潮大提琴", "dropCue": "🔥 静音卡点 1：镜 21 深夜窗外黑影停住凝视时抽空配乐！"},
            {"segment": "S07–S08（镜 22–26）", "music": "BGM 04 九天微光明亮吉他", "dropCue": "全片最温暖舒展的少年友谊高点。"},
            {"segment": "S09–S10（镜 27–34）", "music": "BGM 05 前半紧张弦乐 → 后半悲怆大提琴", "dropCue": "🔥 静音卡点 2：镜 32–33 嘶吼“我恨你”与妈妈变红 0 100% 绝对静音，镜 34 紧拥时悲怆大提琴涌入！"},
            {"segment": "S11–S12（镜 35–41）", "music": "BGM 06 空城极寒泛音 → 终局暗影低频", "dropCue": "🔥 静音卡点 3 & 4：镜 35–36 清晨空床仍是 1 干声直击；镜 38–39 留肉丸与木椅滑开 100% 绝对静音；镜 41 妈妈回响尾字硬切纯黑！"},
        ]
    }
}

out_js = os.path.join(ROOT, "data.js")
with open(out_js, "w", encoding="utf-8") as f:
    f.write("// Auto-generated 《归零》 Round 1 Rough-Cut Workbench Data\nwindow.STORYBOARD_DATA = ")
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write(";\n")
print("UPDATED ->", out_js, f"({len(shots)} shots, {len(default_cuts)} cuts)")
