#!/usr/bin/env python3
"""
Generate all updated Cinema Edition v4 short voice clips (40 crisp lines matching every user edit)
and 4 brand-new cinema Foley/Horror SFX tracks (sfx_11..sfx_14) on LibTV canvas 8f26707594ce426196b051206d4fdd11.
"""
import concurrent.futures
import json
import os
import subprocess
import time
import urllib.request

PROJ = "8f26707594ce426196b051206d4fdd11"
ROOT = os.path.dirname(os.path.abspath(__file__))
VO_DIR = os.path.join(ROOT, "assets/vo_v4")
SFX_DIR = os.path.join(ROOT, "assets/sfx")
os.makedirs(VO_DIR, exist_ok=True)
os.makedirs(SFX_DIR, exist_ok=True)

# (cid, vid, fb_vid, speed, pitch, inten, sfx, text)
VOS = [
    ("v4_012_boyA",      "male-qn-daxuesheng", "male-qn-jingying", 1.15,  2,  25, None, "天呐，你今天真是太美丽了！"),
    ("v4_012_girlB",     "female-tianmei",     "female-shaonv",    1.14,  3,  20, None, "谢谢，我最喜欢你了！"),
    ("v4_013_girlC",     "female-shaonv",      "female-chengshu",  1.15,  2,  20, None, "姐妹，放学一起走呀！"),
    ("v4_013_girlD",     "female-tianmei",     "female-shaonv",    1.15,  3,  20, None, "必须啊，我们是最好的朋友！"),
    ("v4_014_hero",      "male-qn-jingying",   "male-qn-jingying", 0.96, -4, -15, None, "哼……虚伪。"),
    ("v4_015_narr",      "male-qn-jingying",   "male-qn-jingying", 1.06, -1,  -5, None, "七年来，我都是一个人吃午饭。"),
    ("v4_016_narr",      "male-qn-jingying",   "male-qn-jingying", 1.04, -1,  -5, None, "可我从来没害怕过，因为我知道，"),
    ("v4_018_narr",      "male-qn-jingying",   "male-qn-jingying", 1.04,  0,  -5, None, "我头顶上那个 1，是我妈。"),
    ("v4_020_narr",      "male-qn-jingying",   "male-qn-jingying", 1.06,  1,  -5, None, "从小到大，她几乎把所有的心思都放在了我身上。"),
    ("v4_022_mom",       "female-chengshu",    "female-chengshu",  1.06, -1,  -5, None, "回来啦？快趁热吃。"),
    ("v4_029_narr",      "male-qn-jingying",   "male-qn-jingying", 1.06, -2,   0, None, "可在这个镇上，也确实没人喜欢我。"),
    ("v4_030_bullyA",    "male-qn-badao",      "male-qn-jingying", 1.10, -2,  25, None, "整天臭着一张脸，难怪是万年老 1！"),
    ("v4_032_bullyB",    "male-qn-daxuesheng", "male-qn-qingse",   1.12,  2,  15, None, "走吧，小心，别把咱俩数字拉低了。"),
    ("v4_035_narr",      "male-qn-jingying",   "male-qn-jingying", 1.02, -2, -10, None, "我也以为日子会一直这样下去。"),
    ("v4_036_narr",      "male-qn-jingying",   "male-qn-jingying", 1.05, -2,  -5, None, "直到上个月，隔壁的邓恩先生卧床走了。"),
    ("v4_044_narr",      "male-qn-jingying",   "male-qn-jingying", 1.06, -2,  -5, None, "邓恩太太喜欢镇上几乎每一个人。"),
    ("v4_047a_narr",     "male-qn-jingying",   "male-qn-jingying", 1.05, -2,   0, None, "那天早上，所有人的数字都减了 1。"),
    ("v4_047b_hero",     "male-qn-jingying",   "male-qn-jingying", 0.98, -3, -15, None, "除了我……连邓恩太太也不喜欢我。"),
    ("v4_051_narr",      "male-qn-jingying",   "male-qn-jingying", 1.04, -4, -10, None, "当晚，有 14 张床空了。奇怪的是，我头顶上还是 1，但那个东西每天半夜，都会在我窗外停很久。"),
    ("v4_053_narr",      "male-qn-jingying",   "male-qn-jingying", 1.08, -2,   5, None, "镇子眼看就要空了。镇长把所有人叫到了市政厅广场上。"),
    ("v4_054a_mayor",    "presenter_male",     "male-qn-badao",    1.08, -6,  55, "auditorium_echo", "我们必须采取行动！"),
    ("v4_054b_mayor",    "presenter_male",     "male-qn-badao",    1.06, -6,  55, "auditorium_echo", "看着你旁边的人，试着互相喜欢吧！"),
    ("v4_056_sqM",       "male-qn-jingying",   "male-qn-jingying", 1.02, -5,  15, None, "我、我其实挺喜欢你的……"),
    ("v4_057_sqF",       "female-yujie",       "female-chengshu",  1.08,  3,  35, None, "你别这么盯着我看……"),
    ("v4_058_narr",      "male-qn-jingying",   "male-qn-jingying", 1.06, -3,   5, None, "当你拼命想喜欢一个人时，反而会清清楚楚地发现，你其实讨厌他。"),
    ("v4_061_mom",       "female-chengshu",    "female-chengshu",  1.18,  4,  50, None, "快回家！"),
    ("v4_065_theo",      "male-qn-qingse",     "male-qn-daxuesheng",1.08, 2,   0, None, "现在反而清净了。"),
    ("v4_068_narr",      "male-qn-jingying",   "male-qn-jingying", 1.06,  1,   0, None, "后来，我头顶第一次变成了 2。"),
    ("v4_070_narr",      "male-qn-jingying",   "male-qn-jingying", 1.04,  1,   0, None, "原来，我也可以被别人真心喜欢。"),
    ("v4_071_theo",      "male-qn-qingse",     "male-qn-daxuesheng",1.08, 2,   5, None, "怎么总是把爱吃的留到最后啊？"),
    ("v4_073_narr",      "male-qn-jingying",   "male-qn-jingying", 1.05,  0,   0, None, "十天前，西奥带着烤好的饼干送我到家门口。"),
    ("v4_074_theo",      "male-qn-qingse",     "male-qn-daxuesheng",1.10, 2,   5, None, "喏，趁热吃。"),
    ("v4_075_mom",       "female-chengshu",    "female-chengshu",  1.16,  4,  65, None, "别来找我儿子了！外面天天有人消失，你离他远点！"),
    ("v4_078_theo",      "male-qn-qingse",     "male-qn-daxuesheng",1.04, 1,  15, None, "阿姨……我只是烤了饼干想送给他……"),
    ("v4_079_theo",      "male-qn-qingse",     "male-qn-daxuesheng",1.12, 3,  45, None, "你跟阿姨说句话啊！"),
    ("v4_086_mom",       "female-chengshu",    "female-chengshu",  1.04, -1,  -5, None, "别难过，再怎么样，你还有我呢。"),
    ("v4_087_hero_yell", "male-qn-jingying",   "male-qn-jingying", 1.15,  6,  75, None, "够了！什么有一个就够了！你一直不让我交朋友，所以我才没人喜欢！我恨你！"),
    ("v4_097_narr",      "male-qn-jingying",   "male-qn-jingying", 0.96, -5, -15, None, "为什么，头顶上，还是 1。"),
    ("v4_098_narr",      "male-qn-jingying",   "male-qn-jingying", 0.96, -5, -15, None, "原来，这个 1，不是妈妈。"),
    ("v4_099_narr",      "male-qn-jingying",   "male-qn-jingying", 1.02, -4, -10, None, "到了今天，镇上一个人都不剩了。可我的数字，还是 1。"),
]

SFXS = [
    (
        "SFX11_邓恩太太压抑痛哭声",
        "sfx_11_mrs_dunn_cry.mp3",
        "Realistic emotional film foley: a heartbroken elderly woman weeping softly and choking back quiet trembling sobs beside a sickbed in a dead-quiet overcast bedroom, authentic grief, no words, no music."
    ),
    (
        "SFX12_街头女镇民红0惊恐尖叫与众人奔逃",
        "sfx_12_street_scream_run.mp3",
        "Realistic horror thriller street foley: sudden blood-curdling terrified scream of a single woman on a quiet town sidewalk, instantly triggering panicked gasps and chaotic scattered running footsteps fleeing across pavement, cold outdoor air, no music."
    ),
    (
        "SFX13_门外急促拍门与心碎吞咽口水声",
        "sfx_13_theo_swallow_knock.mp3",
        "Intimate realistic cinema foley: three urgent desperate knocks on a solid wooden front door in cold autumn wind, followed by tense quiet stillness, one close-up audible dry gulp swallowing hard in heartbreak and a shaky exhale, no words, no music."
    ),
    (
        "SFX14_终局怪物诡异低笑气息与切黑重击",
        "sfx_14_monster_smile_sting.mp3",
        "Spine-chilling A24 horror finale sound design: freezing silent dark room, one unsettling inhuman low breathy eerie chuckle-exhale barely audible in the dark, immediately slammed by a single terrifying razor-sharp deep cinematic bass hit cutting cleanly to silence, no words."
    ),
]


def extract_url(stdout):
    for line in reversed(stdout.splitlines()):
        line = line.strip()
        if line.startswith("{"):
            try:
                obj = json.loads(line)
                urls = (obj.get("data") or {}).get("url") or []
                if urls:
                    return urls[0]
            except Exception:
                pass
    return None


def run_vo(item):
    cid, vid, fb_vid, speed, pitch, inten, sfx, text = item
    out_path = os.path.join(VO_DIR, f"{cid}.mp3")
    if os.path.exists(out_path) and os.path.getsize(out_path) > 3000:
        print(f"[SKIP VO]  {cid}", flush=True)
        return (cid, True)
    for attempt in range(1, 5):
        use_vid = vid if attempt <= 2 else fb_vid
        node = f"V4_{cid}" if attempt == 1 else f"V4_{cid}_r{attempt}"
        print(f"[START VO] {node} ({use_vid} @{speed}x)", flush=True)
        cmd = [
            "libtv", "node", "create", "-p", PROJ, "-t", "audio", node,
            "-s", "scene=Text-to-Speech",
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
        url = extract_url(res.stdout) if res.returncode == 0 else None
        if url:
            urllib.request.urlretrieve(url, out_path)
            print(f"[DONE VO]  {cid} -> {os.path.getsize(out_path)//1024} KB", flush=True)
            return (cid, True)
        print(f"[RETRY VO {attempt}] {cid}: {(res.stderr or res.stdout)[:140]}", flush=True)
        time.sleep(2 * attempt)
    return (cid, False)


def run_sfx(item):
    name, fname, prompt = item
    out_path = os.path.join(SFX_DIR, fname)
    if os.path.exists(out_path) and os.path.getsize(out_path) > 5000:
        print(f"[SKIP SFX] {fname}", flush=True)
        return (fname, True)
    for attempt in range(1, 4):
        node = name if attempt == 1 else f"{name}_r{attempt}"
        print(f"[START SFX] {node}", flush=True)
        cmd = [
            "libtv", "node", "create", "-p", PROJ, "-t", "audio", node,
            "-s", "model=Seed Audio 1.5",
            "-s", "scene=Sound-Effect",
            "--prompt", prompt, "--run",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        url = extract_url(res.stdout) if res.returncode == 0 else None
        if url:
            urllib.request.urlretrieve(url, out_path)
            print(f"[DONE SFX]  {fname} -> {os.path.getsize(out_path)//1024} KB", flush=True)
            return (fname, True)
        print(f"[RETRY SFX {attempt}] {fname}: {(res.stderr or res.stdout)[:140]}", flush=True)
        time.sleep(3 * attempt)
    return (fname, False)


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as vo_ex, \
         concurrent.futures.ThreadPoolExecutor(max_workers=4) as sfx_ex:
        f_vo = [vo_ex.submit(run_vo, x) for x in VOS]
        f_sfx = [sfx_ex.submit(run_sfx, x) for x in SFXS]
        res = [f.result() for f in (f_vo + f_sfx)]
    ok = sum(1 for _, s in res if s)
    print(f"\nV4 AUDIO SUMMARY: {ok}/{len(res)} succeeded.")
    for k, s in res:
        if not s:
            print(f"  FAILED: {k}")


if __name__ == "__main__":
    main()
