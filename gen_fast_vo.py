#!/usr/bin/env python3
"""
Generate faster-paced, crisper multi-character VO clips for 《归零》 (Round 1 Rough-Cut)
on LibTV canvas 8f26707594ce426196b051206d4fdd11 using Minimax-speech-2.8-hd.
User note: previous speed (0.84-0.92) was too slow -> upgraded to natural brisk 1.06-1.18!
"""
import concurrent.futures
import json
import os
import subprocess
import urllib.request

PROJ = "8f26707594ce426196b051206d4fdd11"
OUT_DIR = "/Users/a1/.gemini/antigravity/scratch/guiling-film-workbench/assets/vo"
os.makedirs(OUT_DIR, exist_ok=True)

# (clip_id, voice_id, speed, pitch, intensity, sound_fx, text)
CLIPS = [
    # S01: 序幕（对标用户定稿前22秒旁白，轻快利落）
    ("vo_01_hero",       "male-qn-jingying", 1.12,  1,  0, None, "在这个镇上，每个人头顶都有一个数字。"),
    ("vo_02_hero",       "male-qn-jingying", 1.12,  1,  0, None, "它代表着镇上有多少人喜欢你，所以这是你见过最友善的镇子。"),
    ("vo_03_hero",       "male-qn-jingying", 1.10, -2, 10, None, "而一旦数字归零，就再也升不回去了。"),
    ("vo_04_hero",       "male-qn-jingying", 1.08, -3, 10, None, "到了早上，你的床就空了，据说会有恐怖的东西来找你。"),
    ("vo_05_hero",       "male-qn-jingying", 1.06, -1,  0, None, "而我头上的数字，一直都是 1。"),
    # S02: 食堂独食
    ("vo_06_hero",       "male-qn-jingying", 1.10,  0,  0, None, "七年来，我都是一个人吃午饭。"),
    ("vo_07_hero",       "male-qn-jingying", 1.10,  0,  0, None, "但我从没害怕过，因为我知道，那一个是我妈。"),
    # S03: 暖灯晚餐与肉丸伏笔
    ("vo_08_hero",       "male-qn-jingying", 1.10,  0,  0, None, "每天晚饭，我都留下最后一颗肉丸，她就笑着说："),
    ("vo_09_mom",        "female-chengshu",  1.06, -2, -10, None, "你总是把最喜欢的留到最后。"),
    ("vo_10_hero",       "male-qn-jingying", 1.10,  0,  0, None, "我哭着回家的时候，她就指着我的数字说："),
    ("vo_11_mom",        "female-chengshu",  1.05, -2, -10, None, "别难过，有一个就够了。妈妈一直都在。"),
    # S04: 邓恩夫妇归零
    ("vo_12_hero",       "male-qn-jingying", 1.12, -2,  0, None, "直到上个月在公交站，邓恩先生突发意外走了。"),
    ("vo_13_hero",       "male-qn-jingying", 1.10, -2,  5, None, "邓恩太太人太爱操心，真正喜欢她的只有老伴。他闭眼那一刻，她的数字变成了 0。"),
    ("vo_14_hero",       "male-qn-jingying", 1.08, -3,  0, None, "她一句话也没说，只是把他抱得更紧了。"),
    # S05: 全镇减1与连锁崩塌
    ("vo_15_hero",       "male-qn-jingying", 1.10, -2,  0, None, "到了早上，她的床空了。可邓恩太太是个老好人，她真心喜欢镇上几乎每一个人。"),
    ("vo_16_hero",       "male-qn-jingying", 1.12, -2,  5, None, "那天早上，全镇几乎每个人的数字都减了 1，除了我。连邓恩太太都不喜欢我。"),
    ("vo_17_hero",       "male-qn-jingying", 1.14, -2, 10, None, "原来镇上有 14 个人，一直只靠她给的那个 1 活着。当晚，14 张床空了。像多米诺骨牌一样，不到一周，镇子空了一半。"),
    ("vo_18_hero",       "male-qn-jingying", 1.10, -2,  5, None, "害怕的人，谁也喜欢不起来。那天傍晚，妈妈头顶的 4，也掉得只剩下 1。那是我给她的 1。"),
    # S06: 深夜空街与窗外凝视
    ("vo_19_hero",       "male-qn-jingying", 1.10, -4, 10, None, "从那晚起，每天半夜，都有个沉重的东西沿着我们这条街慢慢走着。"),
    ("vo_20_hero",       "male-qn-jingying", 1.06, -4, -10, None, "奇怪的是，我头顶明明还是 1。"),
    ("vo_21_hero",       "male-qn-jingying", 1.04, -5, -15, None, "可每天晚上，它都会在我窗外停很久。"),
    # S07: 空食堂重逢与变2
    ("vo_22_hero",       "male-qn-jingying", 1.10,  0,  0, None, "全镇人都在互相躲着的时候，同班的西奥坐到了我对面，他头顶也只剩下 1。"),
    ("vo_23_theo",       "male-qn-qingse",   1.12,  2,  0, None, "现在连装友善的人都没了，坐一起吧，至少没那么吓人。"),
    ("vo_24_hero",       "male-qn-jingying", 1.12,  1,  5, None, "他说看我一个人吃饭一点都不装，让人觉得踏实。那天中午，这辈子第一次，我头顶的数字变成了 2。"),
    # S08: 空街骑车九天微光
    ("vo_25_hero",       "male-qn-jingying", 1.12,  2,  5, None, "有九天，我头顶的数字一直是 2。"),
    ("vo_26_hero",       "male-qn-jingying", 1.10,  1,  0, None, "我这辈子第一次觉得，我不是只能靠妈妈活着的怪胎。"),
    # S09: 门廊赶人与跌回1
    ("vo_27_hero",       "male-qn-jingying", 1.12,  0,  0, None, "直到第十天傍晚，西奥送我到家门口。"),
    ("vo_28_mom_panic",  "female-chengshu",  1.18,  4, 65, None, "离我儿子远点！现在外面到处都是怪物，你别来害他！"),
    ("vo_29_theo_sad",   "male-qn-qingse",   1.06, -1, -15, None, "那你听阿姨的吧。"),
    ("vo_30_hero",       "male-qn-jingying", 1.08, -3,  0, None, "我连拦他一下的勇气都没有。他转身那一秒，我的数字变回了 1。"),
    # S10: 客厅决裂与深夜紧拥
    ("vo_31_mom_fake",   "female-chengshu",  1.08, -1, -5, None, "别难过，那些外人都靠不住。有一个就够了，妈妈一直都在。"),
    ("vo_32_hero_yell",  "male-qn-jingying", 1.16,  6, 75, None, "够了！我不想永远只有一个！是你把他赶走的！我恨你！"),
    ("vo_33_hero_shock", "male-qn-jingying", 1.04, -5, -10, None, "话出口的那一秒，我是真心的。她头顶最后的 1，变成了 0。"),
    ("vo_34_hero_cry",   "male-qn-jingying", 1.04, -4, -10, None, "我整晚都在说对不起。她一句话也没说，只是把我抱得更紧了。"),
    # S11: 清晨空床与半月空城
    ("vo_35_hero",       "male-qn-jingying", 1.06, -4, -10, None, "到了早上，她的床空了。"),
    ("vo_36_hero",       "male-qn-jingying", 1.06, -4,  0, None, "我抬头看了一眼，上面还是 1。我突然明白了，昨天她那么拼命把我锁在身边，不是因为爱我，是因为她只剩我给她的那个 1。原来这一辈子，我自己的妈妈，从来就没喜欢过我。"),
    ("vo_37_hero",       "male-qn-jingying", 1.08, -4, -5, None, "又过了半个月，我走遍了镇上每一户人家，一个人都不剩了。可我的数字，还是写着 1。"),
    # S12: 最后一颗肉丸与终局真相
    ("vo_38_hero",       "male-qn-jingying", 1.06, -4, -10, None, "那天晚上，我把碗吃光，下意识留下了最后一颗肉丸。"),
    ("vo_39_hero",       "male-qn-jingying", 1.04, -5, -15, None, "然后桌子对面，我妈妈的椅子，自己往后滑开了。"),
    ("vo_40_hero",       "male-qn-jingying", 1.04, -5, -10, None, "我终于知道，全镇人的床都空了，为什么只有我还留在这儿。"),
    ("vo_41_mom_echo",   "female-chengshu",  0.98, -3, -15, "spacious_echo", "你总是把最喜欢的，留到最后。"),
]


def run_one(item):
    cid, vid, speed, pitch, inten, sfx, text = item
    out_path = os.path.join(OUT_DIR, f"{cid}.mp3")
    if os.path.exists(out_path) and os.path.getsize(out_path) > 5000:
        print(f"[SKIP]  {cid}", flush=True)
        return (cid, True)
    print(f"[START] {cid} ({vid} @{speed}x)", flush=True)
    def try_gen(use_vid):
        cmd = [
            "libtv", "node", "create", "-p", PROJ, "-t", "audio", f"VO_{cid}",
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
        return subprocess.run(cmd, capture_output=True, text=True)

    res = try_gen(vid)
    if res.returncode != 0 and vid == "male-qn-qingse":
        print(f"[RETRY] {cid} fallback voice -> male-qn-daxuesheng", flush=True)
        res = try_gen("male-qn-daxuesheng")
    if res.returncode != 0:
        print(f"[FAIL]  {cid}: {(res.stderr or res.stdout)[:200]}", flush=True)
        return (cid, False)
    url = None
    for line in reversed(res.stdout.splitlines()):
        line = line.strip()
        if line.startswith("{"):
            try:
                obj = json.loads(line)
                urls = (obj.get("data") or {}).get("url") or []
                if urls:
                    url = urls[0]
                    break
            except Exception:
                pass
    if not url:
        print(f"[FAIL]  {cid}: no url", flush=True)
        return (cid, False)
    urllib.request.urlretrieve(url, out_path)
    print(f"[DONE]  {cid} -> {os.path.getsize(out_path)//1024} KB", flush=True)
    return (cid, True)


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        res = list(ex.map(run_one, CLIPS))
    ok = sum(1 for _, s in res if s)
    print(f"\nVO SUMMARY: {ok}/{len(CLIPS)} succeeded.")


if __name__ == "__main__":
    main()
