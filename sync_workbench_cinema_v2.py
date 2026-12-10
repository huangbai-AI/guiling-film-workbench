#!/usr/bin/env python3
"""
Sync guiling-film-workbench/data.js to the new Cinema Edition v2 (guiling_cinema_v2.mp4):
- Switches meta.demoVideo -> guiling_cinema_v2.mp4
- Updates every shot's line & duration to match the de-narrated Cinema Cut v2 timeline
  (showing pure-visual silent shots, live multi-character dialogue, and the 5 sparse narration lines)
- Adds the 6 real Foley SFX tracks into bgmPlan so they can be auditioned directly in the workbench
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_JS = os.path.join(ROOT, "data.js")
TL_JSON = os.path.join(ROOT, "build_cinema_v2/timeline_cinema.json")

# Import BEATS and S01_CUTS directly from build_guiling_cinema_v2.py
import sys
sys.path.insert(0, ROOT)
import build_guiling_cinema_v2 as v2

SPEAKER_MAP = {
    "cvo_02_girlA":     "【女生A】",
    "cvo_02_girlB":     "【女生B】",
    "cvo_03_mom_hi":    "【妈妈】",
    "fvo_03e_mom":      "【妈妈】",
    "cvo_03_hero_eat":  "【我】",
    "cvo_04_bullyA":    "【霸凌男A】",
    "cvo_04_bullyB":    "【霸凌男B】",
    "cvo_04_mom_hug":   "【妈妈】",
    "cvo_05_dunn_wife": "【邓恩太太】",
    "cvo_06_crowdF":    "【惊恐女镇民】",
    "cvo_06_crowdM":    "【崩溃男镇民】",
    "cvo_06_narr_dunn": "【极简旁白 1/5】",
    "cvo_06_narr_win":  "【极简旁白 2/5】",
    "fvo_07b_mayor":    "【镇长】",
    "cvo_07_sqM":       "【广场男镇民】",
    "cvo_07_sqF":       "【广场女镇民】",
    "cvo_07_mom_run":   "【妈妈】",
    "fvo_08b_theo":     "【西奥】",
    "cvo_08_hero_ok":   "【我】",
    "cvo_08_theo_ball": "【西奥】",
    "cvo_08_hero_thx":  "【我】",
    "cvo_09_theo_box":  "【西奥】",
    "fvo_09b_mom_panic":"【妈妈】",
    "fvo_09c_theo_hurt":"【西奥】",
    "fvo_09d_theo_plea":"【西奥】",
    "fvo_09f_theo_brk": "【西奥】",
    "fvo_10a_mom_fake": "【妈妈】",
    "fvo_10b_hero_yell":"【我（失控嘶吼）】",
    "cvo_10_narr_true": "【极简旁白 3/5】",
    "cvo_10_hero_sorry":"【我（哽咽道歉）】",
    "cvo_11_narr_mom":  "【极简旁白 4/5】",
    "cvo_11_narr_empty":"【极简旁白 5/5】",
    "fvo_12d_mom_echo": "【妈妈（回响）】",
}

SILENT_NOTES = {
    "s02_est":  "（无台词 · 食堂真实嘈杂环境音与餐盘碰撞）",
    "s02_sil":  "（无台词 · 纯画面冷眼对比：独自叉起土豆泥、空荡长桌，吉他轻入）",
    "s03_mem":  "（无台词 · 童年回忆三镜纯默片蒙太奇＋暖灯吉他）",
    "s03_door": "（无台词 · 推门归家，暖光迎面而来）",
    "s03_ball": "（无台词 · 纯动作特写：吃光面条只留最后一颗小肉丸）",
    "s03_glnc": "（无台词 · 暗线伏笔：妈妈眼神微微向上一瞟自己头顶冷白“4”）",
    "s04_walk": "（无台词 · 走廊低头独行）",
    "s04_cry":  "（无台词 · 哭着推门回家，妈妈迎上拥抱）",
    "s04_shdw": "（无台词 · 视觉惊悚伏笔：室内母子相拥，窗外两米暗影悄然凝视）",
    "s05_bed":  "（无台词 · 纯默片呼吸：邓恩先生卧床安详握住老伴的手，手滑落）",
    "s05_zero": "（无台词 · 猩红“0”在泪水中无声炸开，留白给观众想象）",
    "s06_emp":  "（无台词 · 道具叙事：清晨细框老花镜与冷蓝凌乱空床）",
    "s06_step": "（无台词 · 🔥 静音卡点1：音乐抽空，只有深夜街道沉重脚步声一步步逼近窗外）",
    "s07_sq":   "（无台词 · 钟楼广场铅灰压顶，人心惶惶）",
    "s07_boom": "（无台词 · 广场混乱惊呼与逃散音效，冷白数字接连炸成猩红“0”）",
    "s07_m1":   "（无台词 · 视觉震慑：妈妈跑回拉住主角时，头顶“4”已只剩孤零零的“1”）",
    "s08_emp":  "（无台词 · 空荡无人的食堂，只剩西奥端着餐盘走来）",
    "s08_joy":  "（无台词 · 九天微光纯默片蒙太奇：空街骑车、落叶、屋檐躲雨＋明亮木吉他）",
    "s08_two":  "（无台词 · 静默定格：两人头顶数字双双变成亮眼“2”）",
    "s09_back": "（无台词 · 致命沉默：主角看向妈妈颤抖的肩与孤零零“1”，退回门内）",
    "s09_gone": "（无台词 · 视觉心碎：冰冷台阶饼干盒 → 西奥走进雾中抹泪，亮黄“2”变回“1”）",
    "s10_slam": "（无台词 · 重重摔上防盗门巨响，低气压逼近客厅）",
    "s10_red0": "（无台词 · 🔥 静音卡点2：2.5秒绝对死寂，妈妈泪水中冷白“1”炸成猩红“0”）",
    "s10_hug":  "（无台词 · 悲怆独奏大提琴涌入，母子床边紧拥落泪）",
    "s11_rev":  "（无台词 · 🔥 静音卡点3：7.6秒纯死寂视觉大反转——门框空床 → 抬头看自己头顶亮黄“1”依然亮着！）",
    "s12_eat":  "（无台词 · 🔥 静音卡点4：零音乐零旁白，极暗厨房孤灯，吃光只留最后一颗肉丸）",
    "s12_chr":  "（无台词 · 绝对死寂＋真实放勺声＋沉重木椅自行拖刮木地板声）",
    "s12_mon":  "（无台词 · 贴耳次声波缓缓升起，两米黑影端坐在妈妈对面凝视肉丸）",
}

def main():
    with open(DATA_JS, "r", encoding="utf-8") as f:
        raw = f.read()
    m = re.search(r"window\.STORYBOARD_DATA\s*=\s*(\{.*\});\s*$", raw, re.S)
    if not m:
        raise RuntimeError("Cannot parse data.js")
    data = json.loads(m.group(1))

    with open(TL_JSON, "r", encoding="utf-8") as f:
        tl = json.load(f)

    # Aggregate duration per shot id from timeline
    shot_durs = {}
    for s in tl["slides"]:
        sid = s["shot"]
        if isinstance(sid, int):
            shot_durs[sid] = shot_durs.get(sid, 0.0) + s["dur"]

    # Map each shot id -> cinema line(s)
    shot_lines = {}
    for snum, badge, dur, sub in v2.S01_CUTS:
        shot_lines[snum] = f"【S01原声旁白】{sub}"

    for beat in v2.BEATS:
        bid, vo_key, target_db, sub, sub_col, pre_pad, post_pad, cuts, fin, fout = beat
        if bid in ("title", "end"):
            continue
        if vo_key:
            spk = SPEAKER_MAP.get(vo_key, "")
            label = f"{spk}{sub}"
        else:
            label = SILENT_NOTES.get(bid, "（无台词 · 纯画面与音效叙事）")
        for sref, wt, badge in cuts:
            if isinstance(sref, int):
                if sref in shot_lines and shot_lines[sref] != label:
                    # Keep both if shot reused across adjacent beats (e.g. shot 13, 25, 67, 72, 108)
                    shot_lines[sref] = shot_lines[sref] + " / " + label
                else:
                    shot_lines[sref] = label

    data["meta"]["demoVideo"] = "guiling_cinema_v2.mp4"
    data["meta"]["subtitle"] = "4:3 复古电影画幅｜108 镜去旁白电影质感版 · 21 句多角色现场对白 ＋ 纯画面默片叙事 ＋ 6 轨拟音音效 ＋ 6 首分段配乐"
    data["meta"]["globalPromptHeader"] = (
        "【全局设定】4:3 复古电影画幅，{seconds} 秒，35mm 电影胶片实拍质感。主角头顶始终亮黄色“1”（或“2”），妈妈与镇民冷白色，归零刺眼猩红色“0”。"
        "以镜头画面、真实人物对白、细腻微表情与现场拟音动作音效叙事，最大程度去旁白。"
        "开启原生声音生成：仅生成真实角色现场对白、动作拟音与环境声，全程无背景音乐（后期统一铺设分段定制配乐）。严禁归零角色当街消失，无字幕水印。"
    )

    for shot in data["shots"]:
        sid = shot["id"]
        if sid in shot_lines:
            shot["line"] = shot_lines[sid]
        if sid in shot_durs:
            shot["duration"] = round(shot_durs[sid], 1)

    # Update bgmPlan description + append 6 SFX tracks for direct audition
    data["bgmPlan"]["corePrinciple"] = (
        "电影质感版将 S02–S12 旁白砍掉约 85%（全片仅留 5 句极简耳语点题），改为【21 句 10 音色现场戏剧对白 ＋ 大段纯画面无字默片 ＋ 6 轨真实拟音/环境音效（食堂喧嚣、铁柜摔书、深夜沉重脚步、广场恐慌逃散、重摔防盗门、放勺与木椅拖地声）＋ 6 首分段配乐 ＋ 4 处绝对静音卡点】。"
    )
    data["bgmPlan"]["options"] = [
        {
            "id": "option_cinema_v2",
            "recommended": True,
            "title": "去旁白电影质感版（24s 原声开头 ＋ 6 首分段配乐 ＋ 6 轨真实拟音音效 ＋ 4 处绝对静音卡点，已合入 guiling_cinema_v2.mp4）",
            "summary": "告别从头到尾的旁白说明书感：食堂用虚伪对白与冷眼对比、童年与九天用纯画面默片蒙太奇、高潮靠摔门/脚步/放勺拖椅真实拟音与大段死寂留白制造真正的电影窒息感。"
        }
    ]
    # Keep existing 7 BGM tracks, append SFX tracks if not already present
    existing_ids = {t["id"] for t in data["bgmPlan"]["tracks"]}
    sfx_tracks = [
        {
            "id": "sfx_01",
            "name": "SFX 01｜学校食堂人群喧嚣与餐盘环境音（12秒）",
            "file": "assets/sfx/sfx_01_cafeteria.mp3",
            "bpm": "拟音",
            "instruments": "Seed Audio 1.5 校园食堂人声鼎沸与餐具声",
            "usage": "铺在 S02 虚伪对白底下，进入男主孤食特写时收干，拉开冰冷反差。"
        },
        {
            "id": "sfx_02",
            "name": "SFX 02｜走廊撞击铁储物柜与书本散落（3.2秒）",
            "file": "assets/sfx/sfx_02_locker_books.mp3",
            "bpm": "拟音",
            "instruments": "Seed Audio 1.5 金属柜门闷响＋课本哗啦散地",
            "usage": "精准卡在 S04 镜 030 撞击瞬间，先响撞击声再进霸凌嘲讽对白。"
        },
        {
            "id": "sfx_03",
            "name": "SFX 03｜深夜空街缓慢沉重脚步逼近（9.5秒）",
            "file": "assets/sfx/sfx_03_night_footsteps.mp3",
            "bpm": "拟音",
            "instruments": "Seed Audio 1.5 深夜柏油路沉缓脚步声逼近骤停",
            "usage": "S06 静音卡点 1 抽空音乐，最后一步恰好停在镜 052 卧室窗外黑影处。"
        },
        {
            "id": "sfx_04",
            "name": "SFX 04｜广场人群恐慌失控与奔跑逃散（8.5秒）",
            "file": "assets/sfx/sfx_04_square_panic.mp3",
            "bpm": "拟音",
            "instruments": "Seed Audio 1.5 集体惊呼喘息与杂乱急促奔跑脚步",
            "usage": "叠加在 S07 镜 058–061 对视炸红“0”崩塌瞬间。"
        },
        {
            "id": "sfx_05",
            "name": "SFX 05｜重重甩上木门与防盗门锁震响（3.8秒）",
            "file": "assets/sfx/sfx_05_door_slam.mp3",
            "bpm": "拟音",
            "instruments": "Seed Audio 1.5 沉重实木防盗门猛烈闭合闷响",
            "usage": "精准卡在 S10 镜 084 妈妈甩上门隔绝门外西奥的爆发瞬间。"
        },
        {
            "id": "sfx_06",
            "name": "SFX 06｜死寂厨房放勺轻响＋实木餐椅自行拖地（7.0秒）",
            "file": "assets/sfx/sfx_06_spoon_chair_scrape.mp3",
            "bpm": "拟音",
            "instruments": "Seed Audio 1.5 瓷碗轻碰勺声 → 2秒停顿 → 沉重木椅刮擦地板",
            "usage": "S12 静音卡点 4 全程零配乐零旁白，用极其刺耳真实的拖椅声把惊悚拉满！"
        }
    ]
    for st in sfx_tracks:
        if st["id"] not in existing_ids:
            data["bgmPlan"]["tracks"].append(st)

    header = "// Auto-generated 《归零》 108-Shot Cinema Edition v2 Workbench Data\nwindow.STORYBOARD_DATA = "
    with open(DATA_JS, "w", encoding="utf-8") as f:
        f.write(header + json.dumps(data, indent=2, ensure_ascii=False) + ";\n")
    print(f"Updated {DATA_JS}: demoVideo={data['meta']['demoVideo']}, tracks={len(data['bgmPlan']['tracks'])}, shots={len(data['shots'])}")

if __name__ == "__main__":
    main()
