#!/usr/bin/env python3
"""
Generate all expanded, emotionally rich, briskly-paced multi-character VO clips
for 《归零》 Fine-Cut Edition (S02-S12; S01 uses the exact 24.04s original audio!).
"""
import concurrent.futures
import json
import os
import subprocess
import urllib.request

PROJ = "8f26707594ce426196b051206d4fdd11"
OUT_DIR = "/Users/a1/.gemini/antigravity/scratch/guiling-film-workbench/assets/vo_fine"
os.makedirs(OUT_DIR, exist_ok=True)

# (id, voice_id, speed, pitch, intensity, sfx, text)
CLIPS = [
    # --- S02: 学校食堂独食与吐槽虚伪 ---
    ("fvo_02a_hero", "male-qn-jingying", 1.12,  1,   0, None, "看着他们每天拼命找话题、互相赔笑、生怕得罪任何一个人的样子，说实话，我真觉得挺虚伪的。"),
    ("fvo_02b_hero", "male-qn-jingying", 1.12,  0,   0, None, "大家不过是为了保住头顶的数字，才拼了命地去跟别人社交。"),
    ("fvo_02c_hero", "male-qn-jingying", 1.08,  0,   0, None, "所以我七年来一直是一个人吃午饭。可我从来没害怕过，因为我知道，我头顶上那个 1，是我妈。"),

    # --- S03: 婴儿童年闪回、暖灯晚餐与肉丸怪癖 ---
    ("fvo_03a_hero", "male-qn-jingying", 1.08,  1,   0, None, "从我还是个婴儿，一直到我十四岁，她几乎把所有的心思都放在了我身上。"),
    ("fvo_03b_hero", "male-qn-jingying", 1.10,  1,   0, None, "每天放学推开门，桌上永远热着她做好的饭菜。我觉得这世上如果还有什么数字绝对不会作假，那就是我妈。"),
    ("fvo_03c_hero", "male-qn-jingying", 1.10,  1,   0, None, "我这个人其实挺怪的，吃饭的时候，总会把最喜欢吃的东西留到最后，等别的全吃完了，再一口气吃光。"),
    ("fvo_03d_hero", "male-qn-jingying", 1.08,  0,   0, None, "每次看到我碗里只剩最后一颗肉丸，她就会笑着说："),
    ("fvo_03e_mom",  "female-chengshu",  1.04, -2, -10, None, "你呀，总是把最喜欢的留到最后。"),

    # --- S04: 校园被欺负与回家安慰 ---
    ("fvo_04a_hero", "male-qn-jingying", 1.12, -1,   5, None, "可在这个人人都拼命合群的镇上，像我这种孤僻的怪胎，最容易被欺负。"),
    ("fvo_04b_hero", "male-qn-jingying", 1.08, -2,   0, None, "每次我受了委屈、哭着跑回家，妈妈都会抱着我，指着我头顶那个数字说："),
    ("fvo_04c_mom",  "female-chengshu",  1.04, -2, -10, None, "别理他们。再怎么样，你还有我呢，有一个就够了。"),

    # --- S05: 邓恩先生家中卧床自然离世（方案B，不直白解释，留白给观众！）---
    ("fvo_05a_hero", "male-qn-jingying", 1.08, -2,   0, None, "直到上个月，隔壁的邓恩先生在家里卧床走了。"),
    ("fvo_05b_hero", "male-qn-jingying", 1.06, -3,   5, None, "他闭眼那一刻，邓恩太太头顶的数字，变成了 0。"),
    ("fvo_05c_hero", "male-qn-jingying", 1.04, -3,  -5, None, "她一句话也没说，只是把他抱得更紧了。"),

    # --- S06: 空床老花镜、全镇减1与深夜黑影压境 ---
    ("fvo_06a_hero", "male-qn-jingying", 1.08, -2,   0, None, "到了早上，她的床空了。邓恩太太是个老好人，她真心喜欢镇上几乎每一个人。"),
    ("fvo_06b_hero", "male-qn-jingying", 1.10, -2,   5, None, "那天早上，全镇几乎所有人的数字都减了 1，除了我。连邓恩太太都不喜欢我。"),
    ("fvo_06c_hero", "male-qn-jingying", 1.12, -2,  10, None, "原来镇上有 14 个人，一直只靠她给的那个 1 活着。当晚 14 张床空了，像多米诺骨牌一样，第二天，空了 60 张。"),
    ("fvo_06d_hero", "male-qn-jingying", 1.08, -4,  10, None, "从那晚起，每天半夜，都有个沉重的东西沿着我们这条街慢慢走着。"),
    ("fvo_06e_hero", "male-qn-jingying", 1.04, -5, -15, None, "奇怪的是，我头顶明明还是 1，可它每天晚上，都会在我窗外停很久。"),

    # --- S07: 市政厅钟楼广场号召与真心崩塌 ---
    ("fvo_07a_hero",  "male-qn-jingying", 1.12, -2,   5, None, "镇子眼看就要空了。镇长坐不住了，把所有人叫到市政厅广场上，喊着："),
    ("fvo_07b_mayor", "presenter_male",   1.06, -6,  55, "auditorium_echo", "别躲在家里等死了！看着你旁边的人，试着互相喜欢吧！"),
    ("fvo_07c_hero",  "male-qn-jingying", 1.12, -2,   5, None, "每个人都逼着自己盯着旁边人的眼睛，数字反而开始成片往下掉。"),
    ("fvo_07d_hero",  "male-qn-jingying", 1.08, -3,   5, None, "因为当你拼命想喜欢一个人时，反而会清清楚楚地发现，你其实讨厌他。"),
    ("fvo_07e_hero",  "male-qn-jingying", 1.10, -2,   5, None, "就一个下午，镇长亲手撕碎了这座最友善小镇的假面。害怕的人，谁也喜欢不起来。"),
    ("fvo_07f_hero",  "male-qn-jingying", 1.08, -3,   0, None, "我偏过头，看见妈妈头顶的 4，也掉得只剩下 1。那是我给她的 1。"),

    # --- S08: 空食堂重逢与西奥九天微光 ---
    ("fvo_08a_hero", "male-qn-jingying", 1.10,  0,   0, None, "广场崩塌以后，曾经拥挤的食堂彻底空了，只剩我和同班的西奥。他头顶也只剩下 1。"),
    ("fvo_08b_theo", "male-qn-qingse",   1.12,  2,   0, None, "现在全镇都没人装友善了，反而清净。我能坐这儿吗？"),
    ("fvo_08c_hero", "male-qn-jingying", 1.10,  1,   0, None, "他说看我一个人吃饭的样子，一点都不装，让人觉得踏实。"),
    ("fvo_08d_hero", "male-qn-jingying", 1.10,  2,   5, None, "有九天，我头顶的数字一直是 2。我这辈子第一次觉得，我不用只靠妈妈活着，我也可以被别人真心喜欢。"),

    # --- S09: 门廊挡门、西奥痛苦委屈心碎与跌回1 ---
    ("fvo_09a_hero",      "male-qn-jingying", 1.10,  0,   0, None, "直到第十天傍晚，西奥带着烤好的饼干送我到家门口。"),
    ("fvo_09b_mom_panic", "female-chengshu",  1.16,  4,  65, None, "别来找我儿子了！外面天天有人消失，你离他远点！你是不是想害死我们母子俩？！"),
    ("fvo_09c_theo_hurt", "male-qn-qingse",   1.06,  1,  15, None, "阿姨，我不是……我只是烤了饼干想送给他……"),
    ("fvo_09d_theo_plea", "male-qn-qingse",   1.10,  3,  35, None, "你跟阿姨说句话啊！我们这几天不是说好了吗？！"),
    ("fvo_09e_hero",      "male-qn-jingying", 1.06, -3,  -5, None, "我看着妈妈发抖的肩膀，和她头顶摇摇欲坠的 1，一个字都没敢说，反而懦弱地往后退了半步，躲进了门后。"),
    ("fvo_09f_theo_brk",  "male-qn-qingse",   0.98, -2, -20, None, "……原来，你也跟镇上其他人一样。"),
    ("fvo_09g_hero",      "male-qn-jingying", 1.06, -3,   0, None, "他把饼干盒留在台阶上，含着眼泪冲进了冷雾里。那一秒，我头顶的 2，变回了 1。"),

    # --- S10: 客厅大决裂与深夜床边紧拥 ---
    ("fvo_10a_mom_fake",   "female-chengshu",  1.06, -1,  -5, None, "别难过，那些外人都靠不住。再怎么样，你还有我呢，有一个就够了。"),
    ("fvo_10b_hero_yell",  "male-qn-jingying", 1.16,  6,  75, None, "够了！我不想永远只有一个！刚才他那样求我，我连替他说话都不敢！全都是你逼的！我恨你！"),
    ("fvo_10c_hero_shock", "male-qn-jingying", 1.04, -5, -10, None, "话出口的那一秒，我是真心的。她头顶最后的 1，变成了 0。"),
    ("fvo_10d_hero_cry",   "male-qn-jingying", 1.04, -4, -10, None, "我整晚都在说对不起。她一句话也没说，只是把我抱得更紧了。"),

    # --- S11: 清晨妈妈空床仍是1与半月空城 ---
    ("fvo_11a_hero", "male-qn-jingying", 1.06, -4, -10, None, "到了早上，她的床空了。我抬头看了一眼，上面还是 1。"),
    ("fvo_11b_hero", "male-qn-jingying", 1.06, -4,   0, None, "我突然全明白了。昨天她那么拼命把西奥赶走、把我锁在身边，根本不是因为爱我，是因为她只剩我给她的那个 1。"),
    ("fvo_11c_hero", "male-qn-jingying", 1.02, -5, -10, None, "原来从我还是婴儿起，这一辈子，我自己的妈妈，从来就没喜欢过我。"),
    ("fvo_11d_hero", "male-qn-jingying", 1.08, -4,  -5, None, "又过了半个月，我走遍了镇上每一户人家，一个人都不剩了。可我的数字，还是写着 1。"),

    # --- S12: 最后一颗肉丸、木椅滑开与暗影终局 ---
    ("fvo_12a_hero",     "male-qn-jingying", 1.06, -4, -10, None, "那天晚上，我把碗吃光，下意识留下了最后一颗肉丸。"),
    ("fvo_12b_hero",     "male-qn-jingying", 1.02, -5, -15, None, "然后桌子对面，我妈妈的椅子，自己往后滑开了。"),
    ("fvo_12c_hero",     "male-qn-jingying", 1.04, -5, -10, None, "我终于知道，全镇人的床都空了，为什么只有我还留在这儿。"),
    ("fvo_12d_mom_echo", "female-chengshu",  0.98, -3, -15, "spacious_echo", "你呀，总是把最喜欢的，留到最后。"),
]


def run_one(item):
    cid, vid, speed, pitch, inten, sfx, text = item
    out_path = os.path.join(OUT_DIR, f"{cid}.mp3")
    if os.path.exists(out_path) and os.path.getsize(out_path) > 4000:
        print(f"[SKIP]  {cid}", flush=True)
        return (cid, True)
    import time
    for attempt in range(1, 5):
        node_name = f"FVO_{cid}" if attempt == 1 else f"FVO_{cid}_r{attempt}"
        print(f"[START] {node_name} ({vid} @{speed}x)", flush=True)
        cmd = [
            "libtv", "node", "create", "-p", PROJ, "-t", "audio", node_name,
            "-s", "model=Minimax-speech-2.8-hd",
            "-s", f"voice_setting_voice_id={vid}",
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
        time.sleep(3 * attempt)
    return (cid, False)


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        res = list(ex.map(run_one, CLIPS))
    ok = sum(1 for _, s in res if s)
    print(f"\nFINE VO SUMMARY: {ok}/{len(CLIPS)} succeeded.")


if __name__ == "__main__":
    main()
