#!/usr/bin/env python3
"""
Generate the 6 updated Cinema Edition v5 short voice clips matching all user dialogue edits
on LibTV canvas 8f26707594ce426196b051206d4fdd11.
"""
import concurrent.futures
import json
import os
import subprocess
import time
import urllib.request

PROJ = "8f26707594ce426196b051206d4fdd11"
ROOT = os.path.dirname(os.path.abspath(__file__))
VO_DIR = os.path.join(ROOT, "assets/vo_v5")
os.makedirs(VO_DIR, exist_ok=True)

# (cid, vid, fb_vid, speed, pitch, inten, sfx, text)
VOS = [
    ("v5_048_hero",      "male-qn-jingying", "male-qn-jingying", 0.94, -3, -15, None, "除了我……，连邓恩太太也不喜欢我。"),
    ("v5_052_053_narr",  "male-qn-jingying", "male-qn-jingying", 1.04, -4, -10, None, "当晚，有 14 张床空了。奇怪的是，那个东西每天半夜，都会在我窗外停很久。"),
    ("v5_065_narr",      "male-qn-jingying", "male-qn-jingying", 1.05, -2,  -5, None, "广场事件以后，曾经拥挤的食堂彻底空了，只剩我和同班的西奥。他头顶也只剩下 1。"),
    ("v5_075_narr",      "male-qn-jingying", "male-qn-jingying", 1.05,  0,   0, None, "那天，西奥带着烤好的饼干送我到家门口。"),
    ("v5_100_narr",      "male-qn-jingying", "male-qn-jingying", 0.94, -5, -15, None, "为什么，1 还在。"),
    ("v5_104_hero_why",  "male-qn-jingying", "male-qn-jingying", 0.88, -5, -20, None, "为什么……"),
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
        node = f"V5_{cid}" if attempt == 1 else f"V5_{cid}_r{attempt}"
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


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(run_vo, VOS))
    ok = sum(1 for _, s in results if s)
    print(f"\nV5 AUDIO SUMMARY: {ok}/{len(VOS)} succeeded.")
    for cid, s in results:
        if not s:
            print(f"  FAILED: {cid}")


if __name__ == "__main__":
    main()
