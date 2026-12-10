#!/usr/bin/env python3
"""
Generate 23 new live multi-character dialogue clips + ultra-sparse cinema narration
for 《归零》 Cinema Cut v2 (cutting 85% of S02-S12 narration and replacing with live acting!).
"""
import concurrent.futures
import json
import os
import subprocess
import time
import urllib.request

PROJ = "8f26707594ce426196b051206d4fdd11"
OUT_DIR = "/Users/a1/.gemini/antigravity/scratch/guiling-film-workbench/assets/vo_cinema"
os.makedirs(OUT_DIR, exist_ok=True)

# (cid, voice_id, fallback_vid, speed, pitch, intensity, sfx, text)
CLIPS = [
    # S02: 食堂虚伪社交对白（0旁白！）
    ("cvo_02_girlA",      "female-shaonv",      "female-chengshu", 1.12,  2,  15, None, "天呐，你今天这件毛衣也太好看了吧！我真的超喜欢你的！"),
    ("cvo_02_girlB",      "female-tianmei",     "female-shaonv",   1.12,  3,  15, None, "真的吗！你也超好相处的，放学一起走呀！"),
    # S03: 暖灯晚餐母子互动（0旁白！）
    ("cvo_03_mom_hi",     "female-chengshu",    "female-chengshu", 1.06, -1,  -5, None, "回来啦？快趁热吃，今天炖了你最爱的小肉丸。"),
    ("cvo_03_hero_eat",   "male-qn-jingying",   "male-qn-jingying",1.08,  2,  -5, None, "留到最后吃，才香嘛。"),
    # S04: 校园霸凌现场对白 ＋ 妈妈安慰（0旁白！）
    ("cvo_04_bullyA",     "male-qn-badao",      "male-qn-jingying",1.10, -2,  25, None, "哟，万年老 1 啊？整天臭着一张脸，难怪全校没人喜欢你。"),
    ("cvo_04_bullyB",     "male-qn-daxuesheng", "male-qn-qingse",  1.14,  2,  10, None, "走吧，别沾上他的晦气，小心把咱俩数字拉低了。"),
    ("cvo_04_mom_hug",    "female-chengshu",    "female-chengshu", 1.04, -2, -10, None, "又在学校受委屈了？别理他们。再怎么样，你还有我呢，有一个就够了。"),
    # S05: 邓恩家卧室病床（0旁白！仅邓恩太太颤抖低唤）
    ("cvo_05_dunn_wife",  "female-chengshu",    "female-chengshu", 0.86, -6, -25, None, "老头子……老头子……"),
    # S06: 街头路人惊恐失声 ＋ 极简2句点题旁白
    ("cvo_06_crowdF",     "female-yujie",       "female-chengshu", 1.16,  4,  55, None, "怎么回事？！我的数字怎么掉了一个？！"),
    ("cvo_06_crowdM",     "male-qn-daxuesheng", "male-qn-jingying",1.18,  5,  70, None, "我的变零了！谁来喜欢我一下！求求你们！！"),
    ("cvo_06_narr_dunn",  "male-qn-jingying",   "male-qn-jingying",1.08, -2,   0, None, "邓恩太太喜欢镇上几乎每一个人。那天早上，所有人的数字都减了 1，除了我。"),
    ("cvo_06_narr_win",   "male-qn-jingying",   "male-qn-jingying",1.02, -5, -15, None, "从那晚起，它每天半夜，都会在我窗外停很久。"),
    # S07: 市政厅广场强迫对视对白 ＋ 妈妈惊慌催回家（0旁白！）
    ("cvo_07_sqM",        "male-qn-jingying",   "male-qn-jingying",1.05, -5,  15, None, "你……你今天外套真好看，我、我其实挺喜欢你的……"),
    ("cvo_07_sqF",        "female-yujie",       "female-chengshu", 1.12,  3,  35, None, "你别这么盯着我看……你笑得好假，我好害怕……"),
    ("cvo_07_mom_run",    "female-chengshu",    "female-chengshu", 1.16,  3,  45, None, "快回家！快跟我回家！"),
    # S08: 西奥空食堂真实互动（0旁白！）
    ("cvo_08_hero_ok",    "male-qn-jingying",   "male-qn-jingying",1.04,  1, -15, None, "嗯……坐吧。"),
    ("cvo_08_theo_ball",  "male-qn-qingse",     "male-qn-daxuesheng",1.10,2,   5, None, "你老把肉丸留最后，这颗也给你留着。"),
    ("cvo_08_hero_thx",   "male-qn-jingying",   "male-qn-jingying",1.08,  2,  -5, None, "谢谢。"),
    # S09: 门廊送饼干（0旁白！配合已有妈妈失控+西奥委屈求助心碎三连）
    ("cvo_09_theo_box",   "male-qn-qingse",     "male-qn-daxuesheng",1.10,2,   5, None, "我昨晚自己烤的曲奇，趁热吃。"),
    # S10: 客厅极简1句耳语 ＋ 深夜真实哽咽道歉对白
    ("cvo_10_narr_true",  "male-qn-jingying",   "male-qn-jingying",1.00, -5, -15, None, "话出口的那一秒，我是真心的。"),
    ("cvo_10_hero_sorry", "male-qn-jingying",   "male-qn-jingying",1.02, -1,  15, None, "妈……对不起……我不是故意的，对不起，对不起……"),
    # S11: 清晨5秒默片震撼后的极简2句点破
    ("cvo_11_narr_mom",   "male-qn-jingying",   "male-qn-jingying",1.00, -5, -15, None, "原来这一辈子，我自己的妈妈，从来就没喜欢过我。"),
    ("cvo_11_narr_empty", "male-qn-jingying",   "male-qn-jingying",1.06, -4, -10, None, "半个月后，镇上一个人都不剩了。可我的数字，还是 1。"),
]


def run_one(item):
    cid, vid, fb_vid, speed, pitch, inten, sfx, text = item
    out_path = os.path.join(OUT_DIR, f"{cid}.mp3")
    if os.path.exists(out_path) and os.path.getsize(out_path) > 4000:
        print(f"[SKIP]  {cid}", flush=True)
        return (cid, True)
    for attempt in range(1, 5):
        use_vid = vid if attempt <= 2 else fb_vid
        node_name = f"CVO_{cid}" if attempt == 1 else f"CVO_{cid}_r{attempt}"
        print(f"[START] {node_name} ({use_vid} @{speed}x)", flush=True)
        cmd = [
            "libtv", "node", "create", "-p", PROJ, "-t", "audio", node_name,
            "-s", "model=Minimax-speech-2.8-hd",
            "-s", f"voice_setting_voice_id={use_vid}",
            "-s", f"voice_setting_speed={speed}",
            "-s", "language=zh",
            "-s", f"voice_modify_pitch={pitch}",
            "-s", f"voice_modify_intensity={inten}",
        ]
        if sfx:
            cmd += ["-s", f"voice_modify_sound_effects={sfx}"]
        cmd += ["--prompt", text, "--run"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0:
            url = None
            for line in reversed(res.stdout.splitlines()):
                if line.strip().startswith("{"):
                    obj = json.loads(line)
                    urls = (obj.get("data") or {}).get("url") or []
                    if urls:
                        url = urls[0]
                        break
            if url:
                urllib.request.urlretrieve(url, out_path)
                print(f"[DONE]  {cid} -> {os.path.getsize(out_path)//1024} KB", flush=True)
                return (cid, True)
        print(f"[RETRY {attempt}] {cid}: {(res.stderr or res.stdout)[:140]}", flush=True)
        time.sleep(2 * attempt)
    return (cid, False)


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        res = list(ex.map(run_one, CLIPS))
    ok = sum(1 for _, s in res if s)
    print(f"\nCINEMA DIALOGUE SUMMARY: {ok}/{len(CLIPS)} succeeded.")


if __name__ == "__main__":
    main()
