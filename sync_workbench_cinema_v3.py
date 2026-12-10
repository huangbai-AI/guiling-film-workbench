#!/usr/bin/env python3
"""
Sync guiling-film-workbench/data.js to 《归零》 Cinema Edition v3 (guiling_cinema_v3.mp4):
- Switches meta.demoVideo -> guiling_cinema_v3.mp4 + adds version selector (v3/v2/v1)
- Bumps meta.dataVersion -> "v3_cinema_thriller" so browser & server immediately display fresh v3 data
- Updates all 108 shots' `line` and `duration` from timeline_v3.json
- Enriches EVERY shot's `prompt` with explicit, concrete native sound & Foley SFX instructions
  (种类、出现时机、节奏与强弱) so future Seedance/LibTV video generation creates rich native audio!
- Updates bgmPlan with all 8 music tracks (incl. BGM 08 horror climax) + all 10 SFX tracks!
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_JS = os.path.join(ROOT, "data.js")
TL_JSON = os.path.join(ROOT, "build_cinema_v3/timeline_v3.json")

sys.path.insert(0, ROOT)
import build_guiling_cinema_v3 as v3

SPEAKER_MAP = {
    "cvo_02_girlA":     "【女生A】",
    "cvo_02_girlB":     "【女生B】",
    "cvo_02_hero_fake": "【我（低声冷哼）】",
    "fvo_02c_hero":     "【衔接旁白】",
    "fvo_03a_hero":     "【衔接旁白】",
    "cvo_03_mom_hi":    "【妈妈】",
    "fvo_03c_hero":     "【衔接旁白】",
    "fvo_03e_mom":      "【妈妈】",
    "cvo_03_hero_eat":  "【我】",
    "fvo_04a_hero":     "【衔接旁白】",
    "cvo_04_bullyA":    "【霸凌男A】",
    "cvo_04_bullyB":    "【霸凌男B】",
    "cvo_04_mom_hug":   "【妈妈】",
    "fvo_05a_hero":     "【衔接旁白】",
    "cvo_05_dunn_wife": "【邓恩太太（颤抖低唤）】",
    "cvo_06_morning":   "【衔接旁白】",
    "cvo_06_crowdF":    "【惊恐女镇民】",
    "cvo_06_crowdM":    "【崩溃男镇民】",
    "cvo_06_narr_dunn": "【核心旁白】",
    "cvo_06_narr_win":  "【低语旁白】",
    "fvo_07a_hero":     "【衔接旁白】",
    "fvo_07b_mayor":    "【镇长（扩音嘶喊）】",
    "cvo_07_sqM":       "【广场男镇民】",
    "cvo_07_sqF":       "【广场女镇民】",
    "fvo_07d_hero":     "【核心旁白】",
    "cvo_07_mom_run":   "【妈妈（慌乱）】",
    "fvo_07f_hero":     "【核心旁白】",
    "fvo_08a_hero":     "【衔接旁白】",
    "fvo_08b_theo":     "【西奥】",
    "cvo_08_hero_ok":   "【我】",
    "cvo_08_nine_days": "【衔接旁白】",
    "cvo_08_theo_ball": "【西奥】",
    "cvo_08_hero_thx":  "【我】",
    "fvo_09a_hero":     "【衔接旁白】",
    "cvo_09_theo_box":  "【西奥】",
    "fvo_09b_mom_panic":"【妈妈（失控）】",
    "fvo_09c_theo_hurt":"【西奥（委屈）】",
    "fvo_09d_theo_plea":"【西奥（焦急求助）】",
    "fvo_09f_theo_brk": "【西奥（彻底心碎）】",
    "fvo_10a_mom_fake": "【妈妈】",
    "fvo_10b_hero_yell":"【我（失控嘶吼）】",
    "cvo_10_narr_true": "【极简耳语】",
    "cvo_10_hero_sorry":"【我（哽咽道歉）】",
    "cvo_11_still1":    "【震惊低语】",
    "cvo_11_narr_mom":  "【核心真相】",
    "cvo_11_narr_empty":"【衔接旁白】",
    "cvo_12_lastball":  "【低沉衔接】",
    "fvo_12d_mom_echo": "【妈妈（空旷回响）】",
}

SILENT_NOTES = {
    "s02_est":  "（无台词 · 食堂真实嘈杂环境音与餐盘碰撞）",
    "s03_door": "（无台词 · 推开木门咔哒声、室内炖汤香气与暖灯呼吸）",
    "s03_glnc": "（无台词 · 暗线伏笔：暖屋静默一瞬，妈妈微不可察向上一瞟自己头顶冷白“4”）",
    "s04_cry":  "（无台词 · 急促脚步推门回家，压抑抽泣声，妈妈迎上）",
    "s04_shdw": "（无台词 · 视觉惊悚伏笔：室内母子相拥，窗外冷风微拂白纱，两米暗影悄然驻足）",
    "s05_hand": "（无台词 · 极静病室，老旧挂钟低沉滴答，手缓缓滑落床单）",
    "s05_zero": "（无台词 · 压抑哽咽呼吸中，猩红“0”伴随低频微震无声炸开，留白给观众想象）",
    "s06_step": "（无台词 · 🔥静音卡点1：音乐抽空，深夜柏油路极慢极沉重脚步声一步步逼近窗外骤停）",
    "s08_two":  "（无台词 · 温暖轻快呼吸定格：两人头顶数字双双亮成“2”）",
    "s09_back": "（无台词 · 致命沉默：冷雾风声中主角听见妈妈急促发抖的呼吸，懦弱退回门内半步）",
    "s09_gone": "（无台词 · 饼干盒轻落冰冷石阶声，西奥转身走入冷雾抹泪，亮黄“2”熄灭退回“1”）",
    "s10_slam": "（无台词 · 沉重实木防盗门猛然摔上闷响＋金属反锁咔嚓声，低气压逼近客厅）",
    "s10_red0": "（无台词 · 🔥静音卡点2：2.4秒绝对死寂，只有急促抽气声，妈妈冷白“1”炸成猩红“0”）",
    "s10_hug":  "（无台词 · 深夜卧室压抑抽泣与衣料摩擦声，母子紧紧相拥）",
    "s11_rev":  "（无台词 · 🔥静音卡点3：清晨死寂空屋，微弱穿堂冷风与老木地板轻响，推门见妈妈空床）",
    "s12_chr":  "（无台词 · 🔥静音卡点4：死寂厨房轻放银勺清脆一响 → 停顿 → 沉重实木椅自行拖刮木地板刺耳闷响！）",
    "s12_rush": "（⚡终局惊悚快切高潮：0.3s–0.5s 加速回闪全片伏笔[028/035/052/095/097/025/102/104/106]＋心跳骤急＋尖锐拉升音效！）",
    "s12_rev":  "（💥真相炸裂定格：重击巨响瞬间切入冰冷耳鸣死寂，两米暗影端坐妈妈座椅凝视肉丸与主角！）",
}

# Concrete native SFX guidance per shot range for AI video generation prompts (Seedance/LibTV)
def get_native_sfx_cue(sid):
    if 1 <= sid <= 4:
        return "【原生音效】清晨小镇主街微风、远处零星友善寒暄声与轻快脚步声，画面氛围轻松自然，无背景音乐。"
    if 5 <= sid <= 7:
        return "【原生音效】街道人声瞬间骤降一拍，数字归零时伴随极其克制的一声冷暗电流微震与周围路人倒吸凉气声，无背景音乐。"
    if 8 <= sid <= 10:
        return "【原生音效】清晨空卧室极静环境底噪与细微窗帘风声，镜头定格窗外与少年回头时加入低沉压抑的冷风低鸣，无背景音乐。"
    if 11 <= sid <= 13:
        return "【原生音效】学校食堂真实热闹底噪：四周此起彼伏的轻声谈笑、餐盘与不锈钢叉勺清脆碰撞声、刻意夸张的女生笑声，层次自然不盖过对白，无背景音乐。"
    if 14 <= sid <= 17:
        return "【原生音效】周围食堂喧嚣声在镜头切回少年时明显退远变闷，仅保留不锈钢叉子轻碰瓷盘的清脆细响与少年低声冷哼的贴耳质感，无背景音乐。"
    if 18 <= sid <= 20:
        return "【原生音效】柔和温馨的室内暖光环境底噪，婴儿轻柔呼吸声、翻动木盒旧照与轻快温暖的居家日常细微声响，无背景音乐。"
    if 21 <= sid <= 22:
        return "【原生音效】玄关木门轻轻推开的门轴轻响，室内暖融融的炉灶轻微咕嘟炖汤声与瓷碗轻落木桌的清脆声，无背景音乐。"
    if 23 <= sid <= 27:
        return "【原生音效】安静温暖的餐厅环境声：汤勺轻搅清汤与轻碰瓷碗的清脆声响、叉子轻轻扎起小肉丸的细微触碰声、母子柔和自然的对话声，无背景音乐。"
    if sid == 28:
        return "【原生音效】餐桌谈笑声自然停顿两秒，屋里瞬间极静，只有老旧厨房挂钟极其微弱的秒针滴答声，营造不易察觉的暗流，无背景音乐。"
    if sid == 29:
        return "【原生音效】中学走廊空旷微弱回声、远处隐约下课钟声余韵与零散球鞋擦过地面的轻响，无背景音乐。"
    if 30 <= sid <= 32:
        return "【原生音效】开场第0.2秒一声猛烈清脆的金属储物柜撞击巨响（咣当），紧接着数本厚课本哗啦砸落石板走廊并滑开的刺耳回声，随后霸凌同学肆无忌惮的轻蔑嘲笑与渐远脚步声，无背景音乐。"
    if 33 <= sid <= 34:
        return "【原生音效】急促喘息推门声、少年压抑不住的哽咽抽泣、衣物紧紧拥抱的细微摩擦声与妈妈柔和安抚的低语，无背景音乐。"
    if sid == 35:
        return "【原生音效】室内拥抱声渐轻，窗外忽起一阵微凉秋风轻拂白纱窗帘的沙沙声，透出一股压抑寒意，无背景音乐。"
    if 36 <= sid <= 38:
        return "【原生音效】昏暗安静的老年卧室：极慢极沉重的呼吸声逐渐停歇、老木床轻不可闻的一声微响、苍老手指缓缓滑落棉被的布料轻擦声，无背景音乐。"
    if 39 <= sid <= 42:
        return "【原生音效】老妇人颤抖窒息的低声呼唤与压抑痛哭，头顶数字变红归零瞬间伴随一声极轻却刺骨的低频电流闷响，四周彻底沉入死寂，无背景音乐。"
    if 43 <= sid <= 44:
        return "【原生音效】清晨空卧室冷清环境底噪：微弱穿堂风声、老木地板极轻的一声吱呀，彻底空无一人的寂静感，无背景音乐。"
    if 45 <= sid <= 47:
        return "【原生音效】小镇街头陡然爆发的骚动声：惊慌失措的男女叫喊、此起彼伏的急促脚步与人群恐慌喘息，无背景音乐。"
    if 48 <= sid <= 52:
        return "【原生音效】深夜死寂空街与卧室：极慢、极沉重、富有压迫感的落地脚步声（咚……咚……咚……）沿潮湿柏油路一步步由远及近，在镜052窗口正外侧戛然而止，只剩冷风轻拍玻璃窗的细微颤动，无背景音乐。"
    if 53 <= sid <= 55:
        return "【原生音效】空旷广场上不安躁动的人群嗡嗡议论声、冷风呼啸声，紧接着镇长通过复古扩音话筒发出的带轻微回响的激昂嘶喊，无背景音乐。"
    if 56 <= sid <= 57:
        return "【原生音效】广场人群紧张压抑的呼吸声，男女勉强挤出假笑时发颤紧绷的近距离对白声，尴尬窒息，无背景音乐。"
    if 58 <= sid <= 61:
        return "【原生音效】广场瞬间炸开的集体惊呼、尖叫与慌乱奔跑踩踏石板地的杂乱急促脚步声，冷风卷过广场，伴随妈妈急切颤抖的催促呼喊，无背景音乐。"
    if sid == 62:
        return "【原生音效】广场远处尖叫渐退成低沉风声，前景只剩妈妈紧抓主角手臂时急促颤抖的喘息声，无背景音乐。"
    if 63 <= sid <= 67:
        return "【原生音效】几乎空无一人的宽敞食堂空旷回声，西奥端着塑料餐盘走近、轻放餐盘与拉动木椅坐下的清脆真实声响，轻松自然，无背景音乐。"
    if 68 <= sid <= 70:
        return "【原生音效】深秋明媚轻松的户外自然声：自行车链条轻快咔哒转动声、车轮碾过枯黄落叶的沙沙脆响、屋檐下细密轻柔的秋雨滴答声与少年发自内心的轻笑，无背景音乐。"
    if 71 <= sid <= 72:
        return "【原生音效】安静温暖的餐桌环境声，勺子轻盛小肉丸落碗的轻响、少年真挚温和的对白，数字升为2时无浮夸音效，保持克制真实，无背景音乐。"
    if 73 <= sid <= 74:
        return "【原生音效】深秋冷雾傍晚微风声，轻快的木阶脚步声、礼貌轻敲木门两下以及纸盒微响，无背景音乐。"
    if 75 <= sid <= 79:
        return "【原生音效】门廊急促激烈的真实冲突声：防盗木门猛然拉开撞框声、妈妈情绪失控颤抖的尖锐喝斥、拉扯衣袖的布料摩擦声与西奥发颤委屈的急切反驳，情绪层层逼紧，无背景音乐。"
    if 80 <= sid <= 83:
        return "【原生音效】冲突声音骤停，冷雾晚风吹过门廊，主角鞋底在门内木地板轻退半步的细微声响、牛皮纸饼干盒轻轻放在冰冷石阶的闷响，以及西奥转身快步离去渐远的脚步声，无背景音乐。"
    if 84 <= sid <= 85:
        return "【原生音效】第0.3秒一声震耳欲聋的沉重实木防盗门猛然摔响（砰！），紧接着金属反锁栓咔嚓咬合的冰冷清脆声，余震回荡在昏暗压抑的玄关里，无背景音乐。"
    if 86 <= sid <= 89:
        return "【原生音效】死寂昏暗客厅中妈妈略显僵硬的安抚语声，紧接着主角彻底崩溃的甩手衣物摩擦声与震彻屋内的失控嘶吼，嗓音嘶哑带回响，无背景音乐。"
    if 90 <= sid <= 91:
        return "【原生音效】嘶吼尾音瞬间坠入绝对死寂，屋里只剩极轻的颤抖抽气与心跳般的死静空气感，妈妈归零瞬间无任何夸张特效音，极致压抑，无背景音乐。"
    if 92 <= sid <= 93:
        return "【原生音效】深夜昏暗卧室里少年压抑不住的断续哽咽道歉声、床垫轻陷与紧紧拥抱的衣料摩挲声，无背景音乐。"
    if 94 <= sid <= 96:
        return "【原生音效】清晨极寒空屋死寂底噪：房门缓慢推开的极轻吱呀声、远处隐约冷风穿过窗缝的微弱呜咽、空荡卧室的绝对静谧，无背景音乐。"
    if 97 <= sid <= 98:
        return "【原生音效】死寂一瞬后主角极轻的一声倒吸冷气与低沉颤抖的呼吸声，空气仿佛凝固，无背景音乐。"
    if 99 <= sid <= 100:
        return "【原生音效】荒凉空城深秋冷风呼啸声，枯叶被风卷着贴过柏油路面的沙沙干燥摩擦声，远处空荡小镇彻底死寂无半点人声，无背景音乐。"
    if 101 <= sid <= 103:
        return "【原生音效】极暗深夜厨房死寂到听得见微弱电流底噪，第1秒金属汤勺轻轻放落木桌瓷碗旁发出清脆、孤零零的一声“叮”，随后彻底陷入两秒令人窒息的死静，无背景音乐。"
    if 104 <= sid <= 105:
        return "【原生音效】绝对死寂中骤然响起极其真实刺耳的沉重实木餐椅腿自行向后拖刮陈旧木地板的摩擦声（咯吱——嘎——），节奏缓慢、滞重、充满非人压迫感，由弱渐强再戛然而止，无背景音乐。"
    if sid == 106:
        return "【原生音效】拖椅声刚落，只剩少年瞬间僵住的急促心跳感与微不可闻的颤抖吸气声，惊悚张力拉满，无背景音乐。"
    if sid == 107:
        return "【原生音效】贴近耳膜的极低沉空气压迫颤鸣与加速心跳般闷响，伴随餐桌对面漆黑阴影中隐约传来的极轻木椅承重吱呀声，惊悚气息骤升，无背景音乐。"
    if sid == 108:
        return "【原生音效】画面定格暗影怪物瞬间伴随一声短促震撼的低频重击与骤然收干的冰冷耳鸣死寂，随后响起妈妈带着空旷诡异回响的低语“你呀，总是把最喜欢的，留到最后”，尾字落地后0.1秒瞬间切断全部声音进入纯黑，无背景音乐。"
    return "【原生音效】真实细腻的现场环境与动作拟音，无背景音乐。"


def main():
    with open(DATA_JS, "r", encoding="utf-8") as f:
        raw = f.read()
    m = re.search(r"window\.STORYBOARD_DATA\s*=\s*(\{.*\});\s*$", raw, re.S)
    if not m:
        raise RuntimeError("Cannot parse data.js")
    data = json.loads(m.group(1))

    with open(TL_JSON, "r", encoding="utf-8") as f:
        tl = json.load(f)

    # Aggregate primary duration per shot id (ignore rapid flash-cut repeats in s12_rush for earlier shots)
    shot_durs = {}
    for s in tl["slides"]:
        sid = s["shot"]
        if isinstance(sid, int):
            if s["beat"] == "s12_rush" and sid < 106:
                continue
            shot_durs[sid] = shot_durs.get(sid, 0.0) + s["dur"]

    shot_lines = {}
    for snum, badge, dur, sub in v3.S01_CUTS:
        shot_lines[snum] = f"【S01原声旁白】{sub}"

    for beat in v3.BEATS:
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
                # Do not overwrite earlier shots' lines with s12_rush flashback cues!
                if bid == "s12_rush" and sref < 107:
                    continue
                if sref in shot_lines and shot_lines[sref] != label:
                    shot_lines[sref] = shot_lines[sref] + " / " + label
                else:
                    shot_lines[sref] = label

    # Meta + version switcher right inside the workbench!
    data["meta"]["dataVersion"] = "v3_cinema_thriller"
    data["meta"]["demoVideo"] = "guiling_cinema_v3.mp4"
    data["meta"]["demoVersions"] = [
        {"file": "guiling_cinema_v3.mp4", "label": "v3 最新电影质感惊悚终局版（转场旁白补齐＋10轨音效＋终局快切高潮）"},
        {"file": "guiling_cinema_v2.mp4", "label": "v2 极简去旁白对照版（4分55秒）"},
        {"file": "guiling_fine_v1.mp4",   "label": "v1 初版完整旁白精细版（5分12秒）"},
    ]
    data["meta"]["subtitle"] = (
        "4:3 复古电影画幅｜108 镜电影质感 v3 · 现场对白＋必要转场旁白＋10 轨原生音效＋终局真相惊悚快切高潮"
    )
    data["meta"]["globalPromptHeader"] = (
        "【全局设定】4:3 复古电影画幅，{seconds} 秒，35mm 电影胶片实拍质感。主角头顶始终亮黄色“1”（或“2”），妈妈与镇民冷白色，归零刺眼猩红色“0”。"
        "镜头、表演、对白、必要衔接旁白与原生音效深度配合。"
        "开启原生声音生成：严格按每镜【原生音效】中的声音种类、出现时机、节奏和强弱随画面原生生成真实对白、环境音与动作拟音，全程无背景音乐（7首分段定制配乐后期统一铺设）。严禁归零角色当街消失，无字幕水印。"
    )

    for shot in data["shots"]:
        sid = shot["id"]
        if sid in shot_lines:
            shot["line"] = shot_lines[sid]
        if sid in shot_durs:
            shot["duration"] = round(shot_durs[sid], 1)
        # Strip any previous appended 【原生音效】 block before appending clean fresh one
        base_prompt = re.sub(r"\s*【原生音效】.*$", "", shot["prompt"], flags=re.S).strip()
        sfx_cue = get_native_sfx_cue(sid)
        # Also include spoken line cue if this shot has dialogue/narration
        line_str = shot["line"]
        if sid == 107:
            sfx_cue = (
                sfx_cue + " 【后期剪辑快切说明】本镜接 0.3s–0.5s 加速回闪全片 9 处伏笔（镜028/035/052/095/097/025/102/104/106）叠加 BGM08 惊悚弦乐暴冲与心跳拉升音效，重击切入镜108！"
            )
        shot["prompt"] = f"{base_prompt}\n{sfx_cue}"

    # Update bgmPlan with ALL 8 music tracks + ALL 10 Foley/Horror SFX tracks!
    data["bgmPlan"]["corePrinciple"] = (
        "v3 电影质感版实现了【自然叙事转场 ＋ 真实多角色对白 ＋ 10 轨电影拟音/惊悚音效 ＋ 7 首分段配乐（含全新 BGM08 终局真相惊悚快切高潮）】的平衡："
        "所有场景切换补齐了必要衔接旁白（含 S02 男主冷哼“真虚伪”接“因为我知道，我头顶上那个 1，是我妈”），每条视频生成提示词均内嵌了具体原生音效；"
        "终局揭晓段改为【死寂放勺拖椅 → 10 镜加速伏笔回闪快切 ＋ 惊悚心跳弦乐暴冲 → 震撼重击切入镜108暗影端坐 ＋ 冰冷耳鸣死寂 → 妈妈回响硬切纯黑】！"
    )
    data["bgmPlan"]["options"] = [
        {
            "id": "option_cinema_v3",
            "recommended": True,
            "title": "v3 平衡电影质感＋终局惊悚快切版（原声开头 ＋ 7 首分段配乐 ＋ 10 轨拟音/惊悚音效 ＋ 4 处静音卡点，已合入 guiling_cinema_v3.mp4）",
            "summary": "保留电影级现场对白与留白，补齐所有关键场次转场旁白消除跳戏感；S11 清晨空床起心跳低脉，S12 终局用 10 镜加速回闪快切＋惊悚暴冲弦乐＋重击耳鸣死寂把真相揭晓的情绪彻底推到脊背发凉！"
        }
    ]

    data["bgmPlan"]["tracks"] = [
        {
            "id": "s01_orig",
            "name": "S01 原声轨｜24秒参考样片原始音轨（原版怪诞拨弦＋原声旁白）",
            "file": "assets/vo/s01_ref_original_24s.wav",
            "bpm": "原版",
            "instruments": "原片怪诞拨弦＋原声旁白＋窗外重音",
            "usage": "直接用于 S01 镜 001–010，100% 保留你最满意的开头质感。"
        },
        {
            "id": "bgm_02",
            "name": "BGM 02｜暖灯与童年木吉他（60秒）",
            "file": "assets/bgm/bgm_02_warm_home.mp3",
            "bpm": "74 BPM",
            "instruments": "复古指弹木吉他 + 柔和毡音钢琴",
            "usage": "专配 S02 衔接引出妈妈、S03 童年闪回与晚餐肉丸、S04 委屈安慰。"
        },
        {
            "id": "bgm_03",
            "name": "BGM 03｜邓恩离世与多米诺寒潮（60秒）",
            "file": "assets/bgm/bgm_03_domino_dread.mp3",
            "bpm": "64 BPM",
            "instruments": "冰冷大提琴长弓 + 缓慢心跳低频",
            "usage": "专配 S05 卧床离世与 S06 街头崩溃（镜 048–052 深夜脚步与窗外凝视抽空音乐）。"
        },
        {
            "id": "bgm_07",
            "name": "BGM 07｜市政厅广场滴答恐慌交响（60秒）",
            "file": "assets/bgm/bgm_07_townhall_collapse.mp3",
            "bpm": "94 BPM",
            "instruments": "紧迫滴答时钟脉冲 + 层层爬升失谐弦乐交响",
            "usage": "专配 S07 镇长号召、对视炸红0、人群逃散与妈妈掉成1。"
        },
        {
            "id": "bgm_04",
            "name": "BGM 04｜西奥九天微光少年原声（60秒）",
            "file": "assets/bgm/bgm_04_nine_days_light.mp3",
            "bpm": "102 BPM",
            "instruments": "明亮指弹木吉他 + 轻柔刷鼓 + 舒展弦乐",
            "usage": "专配 S08 空食堂重逢、九天阳光骑车躲雨与夹肉丸双双跳成2。"
        },
        {
            "id": "bgm_05",
            "name": "BGM 05｜门廊心碎与悲怆独奏大提琴（60秒）",
            "file": "assets/bgm/bgm_05_porch_tragic_cello.mp3",
            "bpm": "62 BPM",
            "instruments": "前半急促紧绷弦乐 → 后半催泪悲怆独奏大提琴",
            "usage": "前半配 S09 门廊挡门与西奥心碎；S10 嘶吼红0绝对静音后，后半悲怆大提琴涌入深夜哽咽道歉紧拥。"
        },
        {
            "id": "bgm_06",
            "name": "BGM 06｜空城极寒泛音与暗影低鸣（60秒）",
            "file": "assets/bgm/bgm_06_empty_town_finale.mp3",
            "bpm": "50 BPM",
            "instruments": "极寒玻璃感高音泛音 → 贴耳次声波暗影共鸣",
            "usage": "配 S11 清晨明白妈妈真相后的空城极寒，以及终局妈妈回响底下的极微弱压迫暗鸣。"
        },
        {
            "id": "bgm_08",
            "name": "🔥 BGM 08｜终局真相惊悚快切暴冲高潮（30秒·v3全新！）",
            "file": "assets/bgm/bgm_08_truth_horror_climax.mp3",
            "bpm": "90→132 BPM",
            "instruments": "骤急惊悚心跳低脉 + 刺耳失谐小提琴尖啸爬升 + 铜管惊悚炸点断崖收静",
            "usage": "前半低沉心跳轻铺 S11“可我头顶上还是1”；后半 20s–27.5s 精准咬合 S12 10 镜加速回闪快切，在 26.2s 最高炸点硬砸入镜 108 怪物正脸！"
        },
        {
            "id": "sfx_01",
            "name": "SFX 01｜学校食堂喧嚣与餐盘碰撞（12秒）",
            "file": "assets/sfx/sfx_01_cafeteria.mp3",
            "bpm": "拟音",
            "instruments": "Seed Audio 1.5 校园食堂真实环境底噪",
            "usage": "铺在 S02 虚伪对白底下，在男主冷哼“真虚伪”后收干切入暖灯吉他。"
        },
        {
            "id": "sfx_02",
            "name": "SFX 02｜撞击铁储物柜与书本哗啦散落（3.2秒）",
            "file": "assets/sfx/sfx_02_locker_books.mp3",
            "bpm": "拟音",
            "instruments": "Seed Audio 1.5 金属柜门巨响＋课本砸地回声",
            "usage": "精准卡在 S04 镜 030 撞击瞬间，先响撞击再进霸凌嘲讽。"
        },
        {
            "id": "sfx_03",
            "name": "SFX 03｜深夜空街缓慢沉重脚步逼近骤停（9.5秒）",
            "file": "assets/sfx/sfx_03_night_footsteps.mp3",
            "bpm": "拟音",
            "instruments": "Seed Audio 1.5 沉重脚步逼近与冷风拂窗",
            "usage": "S06 静音卡点 1 抽空音乐，最后一步恰好停在镜 052 卧室窗外黑影处。"
        },
        {
            "id": "sfx_04",
            "name": "SFX 04｜广场人群恐慌尖叫与奔跑逃散（8.5秒）",
            "file": "assets/sfx/sfx_04_square_panic.mp3",
            "bpm": "拟音",
            "instruments": "Seed Audio 1.5 集体惊呼喘息与杂乱逃散脚步",
            "usage": "叠加在 S07 镜 058–061 对视炸红“0”崩塌瞬间。"
        },
        {
            "id": "sfx_05",
            "name": "SFX 05｜重重甩上防盗木门与反锁震响（3.8秒）",
            "file": "assets/sfx/sfx_05_door_slam.mp3",
            "bpm": "拟音",
            "instruments": "Seed Audio 1.5 沉重木门猛关闷响＋门锁声",
            "usage": "精准卡在 S10 镜 084 妈妈甩上门隔绝门外西奥的爆发点。"
        },
        {
            "id": "sfx_06",
            "name": "SFX 06｜死寂厨房放勺轻响＋实木椅自行拖地（7.0秒）",
            "file": "assets/sfx/sfx_06_spoon_chair_scrape.mp3",
            "bpm": "拟音",
            "instruments": "Seed Audio 1.5 瓷碗放勺一响 → 停顿 → 刺耳木椅拖刮木地板",
            "usage": "S12 静音卡点 4 零音乐下彻底拉满鸡皮疙瘩！"
        },
        {
            "id": "sfx_07",
            "name": "🔥 SFX 07｜真相快切惊悚心跳与弦乐拉升（12秒·v3新增）",
            "file": "assets/sfx/sfx_07_horror_riser_stinger.mp3",
            "bpm": "惊悚音效",
            "instruments": "Seed Audio 1.5 骤急心跳＋金属感尖锐上升噪波＋转场低频冲击",
            "usage": "叠入 S12 10 镜加速回闪快切，与 BGM08 同步推升心理压迫感。"
        },
        {
            "id": "sfx_08",
            "name": "🔥 SFX 08｜惊悚真相重击与冰冷耳鸣死寂（3.0秒·v3新增）",
            "file": "assets/sfx/sfx_08_horror_impact_ring.mp3",
            "bpm": "惊悚音效",
            "instruments": "Seed Audio 1.5 震撼低频重击炸点 → 瞬间转极寒高频耳鸣死寂",
            "usage": "严丝合缝卡在镜 108 暗影怪物端坐亮相瞬间，重击完只剩窒息耳鸣托起妈妈回响！"
        },
        {
            "id": "sfx_09",
            "name": "SFX 09｜冷秋风声与远方空荡校园钟声（8.0秒·v3新增）",
            "file": "assets/sfx/sfx_09_autumn_wind_bell.mp3",
            "bpm": "环境音",
            "instruments": "Seed Audio 1.5 深秋枯叶冷风＋远处孤寂校园钟声",
            "usage": "润色 S04 校园走廊转场与 S11 半月后荒凉空城风声。"
        },
        {
            "id": "sfx_10",
            "name": "SFX 10｜清晨空屋冷风与老木地板微响（8.0秒·v3新增）",
            "file": "assets/sfx/sfx_10_morning_room_silence.mp3",
            "bpm": "环境音",
            "instruments": "Seed Audio 1.5 清晨空屋冷风穿堂与老木地板极轻吱呀",
            "usage": "润色 S06 邓恩太太空床与 S11 妈妈空床的寒意死寂。"
        }
    ]

    data["bgmPlan"]["timelineCues"] = [
        {
            "segment": "S01（镜 001–010 ＋ 片头《归零》）",
            "music": "直接沿用 24s 原片音轨 ＋ 片头低频重击",
            "dropCue": "24.04s 少年回头说完“1”砸出《归零》片头彻底切断。"
        },
        {
            "segment": "S02–S04（镜 011–035）",
            "music": "SFX01 食堂喧嚣 → BGM 02 暖灯木吉他（S04 霸凌暂收配乐，给 SFX02 铁柜撞击留声）",
            "dropCue": "虚伪夸赞后男主冷哼“真虚伪”接旁白“因为我知道那个 1 是我妈”自然切入童年闪回；镜 028 微瞟与镜 035 窗外暗影无字留白。"
        },
        {
            "segment": "S05–S06（镜 036–052）",
            "music": "BGM 03 冰冷大提琴寒潮 ＋ SFX10 清晨空屋 / SFX03 深夜脚步",
            "dropCue": "🔥 静音卡点 1：镜 048–052 抽空音乐，仅留深夜沉重脚步逼近并在镜 052 窗外骤停！"
        },
        {
            "segment": "S07（镜 053–062）",
            "music": "BGM 07 市政厅滴答恐慌交响 ＋ SFX04 广场恐慌逃散",
            "dropCue": "镇长扩音起滴答，男女尴尬对视炸红0，恐慌交响推顶，点破妈妈只剩主角给的“1”。"
        },
        {
            "segment": "S08（镜 063–072）",
            "music": "BGM 04 九天微光明亮少年原声",
            "dropCue": "空食堂重逢自然衔接，九天阳光蒙太奇温暖舒展，双双亮“2”定格。"
        },
        {
            "segment": "S09–S10（镜 073–093）",
            "music": "BGM 05 前半紧绷弦乐 ＋ SFX05 摔门 → 绝对静音 → BGM 05 悲怆独奏大提琴",
            "dropCue": "🔥 静音卡点 2：镜 087–091 嘶吼“我恨你”与妈妈红0 100% 绝对死寂；镜 092 哽咽道歉时悲怆独奏大提琴猛然涌入！"
        },
        {
            "segment": "S11（镜 094–100）",
            "music": "🔥 静音卡点 3（SFX10 清晨空屋）→ BGM08 低沉心跳起搏 → BGM06 极寒泛音 ＋ SFX09 空城冷风",
            "dropCue": "推门空床死寂 5 秒 → 抬头仍见亮黄“1”瞬间心跳起搏，点破“妈妈从未喜欢过我”切入半月空城。"
        },
        {
            "segment": "S12 终局惊悚大揭晓（镜 101–108）",
            "music": "🔥 静音卡点 4（SFX06 放勺与拖椅）→ ⚡ BGM08 惊悚暴冲 ＋ SFX07 心跳拉升（10 镜加速回闪快切）→ 💥 SFX08 重击耳鸣死寂",
            "dropCue": "零音乐放勺拖椅蓄满窒息 → 镜107起 10 镜 0.3s–0.5s 加速回闪所有伏笔，BGM08 在 26.2s 最高尖啸砸入镜 108 暗影怪物正脸，瞬间坠入耳鸣死寂响起妈妈回响，尾字 0.12s 硬切纯黑！"
        }
    ]

    header = "// Auto-generated 《归零》 108-Shot Cinema Edition v3 Workbench Data\nwindow.STORYBOARD_DATA = "
    with open(DATA_JS, "w", encoding="utf-8") as f:
        f.write(header + json.dumps(data, indent=2, ensure_ascii=False) + ";\n")
    print(f"Synced v3 -> {DATA_JS}: demoVideo={data['meta']['demoVideo']}, tracks={len(data['bgmPlan']['tracks'])}, shots={len(data['shots'])}")


if __name__ == "__main__":
    main()
