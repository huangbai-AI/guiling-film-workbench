#!/usr/bin/env python3
"""
Generate all new audio assets for 《归零》 Cinema Cut v3:
- 5 crisp new VO lines (S02 scoff "真虚伪", S06/S08/S11/S12 tight scene bridges)
- 1 escalating psychological horror thriller climax BGM (bgm_08_truth_horror_climax.mp3)
- 4 cinema Foley & horror thriller SFX tracks (sfx_07..sfx_10)
"""
import concurrent.futures
import json
import os
import subprocess
import time
import urllib.request

PROJ = "8f26707594ce426196b051206d4fdd11"
ROOT = "/Users/a1/.gemini/antigravity/scratch/guiling-film-workbench"
VO_DIR = os.path.join(ROOT, "assets/vo_cinema")
BGM_DIR = os.path.join(ROOT, "assets/bgm")
SFX_DIR = os.path.join(ROOT, "assets/sfx")
os.makedirs(VO_DIR, exist_ok=True)
os.makedirs(BGM_DIR, exist_ok=True)
os.makedirs(SFX_DIR, exist_ok=True)

VOS = [
    ("cvo_02_hero_fake",  "male-qn-jingying", 1.02, -3, -10, "真虚伪。"),
    ("cvo_06_morning",    "male-qn-jingying", 1.04, -3, -10, "到了早上，她的床空了。"),
    ("cvo_08_nine_days",  "male-qn-jingying", 1.10,  2,   5, "那九天，我头顶一直是 2。我第一次觉得，我也可以被别人真心喜欢。"),
    ("cvo_11_still1",     "male-qn-jingying", 0.98, -5, -15, "她的床空了……可我头顶上，还是 1。"),
    ("cvo_12_lastball",   "male-qn-jingying", 1.02, -5, -15, "那天晚上，我吃光了碗，下意识留下了最后一颗肉丸。"),
]

BGMS = [
    (
        "BGM08_终局真相惊悚快切高潮",
        "bgm_08_truth_horror_climax.mp3",
        30000,
        "Instrumental only, strictly no vocals, no lyrics, no choir. Terrifying A24 psychological horror-thriller climax revelation film score, accelerating tension from 90 BPM to 132 BPM. Opens with frantic low pounding heartbeat bass pulses and uneasy trembling strings, then rapidly escalates with piercing dissonant shrieking horror violins (Psycho and Hereditary style), grinding brass swells, sharp rhythmic staccato hits and an unbearable rising pitch crescendo that explodes into a shocking dissonant horror climax peak."
    ),
]

SFXS = [
    (
        "SFX07_真相快切惊悚心跳与弦乐拉升",
        "sfx_07_horror_riser_stinger.mp3",
        "Horror thriller film sound design for rapid flashback montage: intense frantic human heartbeat pounding faster and louder combined with a chilling screeching metallic violin riser and sharp rhythmic dark whoosh-hit accents building unrelenting dread toward a terrifying climax peak, no vocals."
    ),
    (
        "SFX08_惊悚真相重击与耳鸣死寂",
        "sfx_08_horror_impact_ring.mp3",
        "Horror movie jump-scare revelation sting: one massive bone-rattling deep cinematic sub-bass impact slam with sharp dissonant metallic screech that instantly cuts into an eerie, cold high-pitched tinnitus ear-ringing stillness, no voices."
    ),
    (
        "SFX09_冷秋风声与远方空荡校园钟声",
        "sfx_09_autumn_wind_bell.mp3",
        "Realistic melancholic cinema atmosphere: cold empty autumn wind softly blowing dry leaves across quiet asphalt street with a single distant lonely vintage school bell chime fading into quietness, no music, no voices."
    ),
    (
        "SFX10_清晨空屋冷风与老木地板微响",
        "sfx_10_morning_room_silence.mp3",
        "Eerie realistic quiet morning house room tone: cold faint draft through a cracked window, one subtle creak of old wooden hallway floorboards in dead stillness, tense empty house atmosphere, no music, no voices."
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


def gen_vo(item):
    cid, vid, speed, pitch, inten, text = item
    out_path = os.path.join(VO_DIR, f"{cid}.mp3")
    if os.path.exists(out_path) and os.path.getsize(out_path) > 3000:
        print(f"[SKIP VO]  {cid}", flush=True)
        return (cid, True)
    for attempt in range(1, 5):
        node = f"V3_{cid}" if attempt == 1 else f"V3_{cid}_r{attempt}"
        print(f"[START VO] {node}", flush=True)
        cmd = [
            "libtv", "node", "create", "-p", PROJ, "-t", "audio", node,
            "-s", "model=Minimax-speech-2.8-hd",
            "-s", f"voice_setting_voice_id={vid}",
            "-s", f"voice_setting_speed={speed}",
            "-s", "language=zh",
            "-s", f"voice_modify_pitch={pitch}",
            "-s", f"voice_modify_intensity={inten}",
            "--prompt", text, "--run",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        url = extract_url(res.stdout) if res.returncode == 0 else None
        if url:
            urllib.request.urlretrieve(url, out_path)
            print(f"[DONE VO]  {cid} -> {os.path.getsize(out_path)//1024} KB", flush=True)
            return (cid, True)
        print(f"[RETRY VO {attempt}] {cid}: {(res.stderr or res.stdout)[:140]}", flush=True)
        time.sleep(2 * attempt)
    return (cid, False)


def gen_bgm(item):
    name, fname, ms, prompt = item
    out_path = os.path.join(BGM_DIR, fname)
    if os.path.exists(out_path) and os.path.getsize(out_path) > 40000:
        print(f"[SKIP BGM] {fname}", flush=True)
        return (fname, True)
    for attempt in range(1, 4):
        node = name if attempt == 1 else f"{name}_r{attempt}"
        print(f"[START BGM] {node}", flush=True)
        cmd = [
            "libtv", "node", "create", "-p", PROJ, "-t", "audio", node,
            "-s", "model=ElevenMusic V3",
            "-s", "scene=Music",
            "-s", f"music_length_ms={ms}",
            "-s", "force_instrumental=1",
            "--prompt", prompt, "--run",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        url = extract_url(res.stdout) if res.returncode == 0 else None
        if url:
            urllib.request.urlretrieve(url, out_path)
            print(f"[DONE BGM]  {fname} -> {os.path.getsize(out_path)//1024} KB", flush=True)
            return (fname, True)
        print(f"[RETRY BGM {attempt}] {fname}: {(res.stderr or res.stdout)[:140]}", flush=True)
        time.sleep(3 * attempt)
    return (fname, False)


def gen_sfx(item):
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
    # Run BGM & SFX in parallel alongside 2-worker VO queue
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as vo_ex, \
         concurrent.futures.ThreadPoolExecutor(max_workers=4) as fx_ex:
        f_vos = [vo_ex.submit(gen_vo, x) for x in VOS]
        f_bgms = [fx_ex.submit(gen_bgm, x) for x in BGMS]
        f_sfxs = [fx_ex.submit(gen_sfx, x) for x in SFXS]
        results = [f.result() for f in (f_vos + f_bgms + f_sfxs)]
    ok = sum(1 for _, s in results if s)
    print(f"\nV3 MEDIA SUMMARY: {ok}/{len(results)} succeeded.")
    for k, s in results:
        if not s:
            print(f"  FAILED: {k}")


if __name__ == "__main__":
    main()
