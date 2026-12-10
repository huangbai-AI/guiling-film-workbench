#!/usr/bin/env python3
"""Generate 6 authentic cinema Foley & ambience sound effects using LibTV Seed Audio 1.5 (Sound-Effect)."""
import concurrent.futures
import json
import os
import subprocess
import time
import urllib.request

PROJ = "8f26707594ce426196b051206d4fdd11"
OUT_DIR = "/Users/a1/.gemini/antigravity/scratch/guiling-film-workbench/assets/sfx"
os.makedirs(OUT_DIR, exist_ok=True)

SFXS = [
    ("SFX01_食堂环境底噪", "sfx_01_cafeteria.mp3",
     "Realistic subtle school cafeteria ambience, distant soft muffled teenage chatter, light porcelain plates and metal forks clinking softly, natural indoor room tone, no music."),
    ("SFX02_储物柜撞击与书本散落", "sfx_02_locker_books.mp3",
     "Realistic cinema foley: loud metallic school locker bang impact followed immediately by several heavy textbooks slamming and scattering across a hard stone hallway floor, realistic echo, no music."),
    ("SFX03_深夜沉重脚步停在窗外", "sfx_03_night_footsteps.mp3",
     "Eerie horror film foley: slow, extremely heavy, dread-inducing footsteps walking steadily on damp quiet asphalt street at midnight, then abruptly stopping dead silent, faint cold autumn night wind brushing a window, no music."),
    ("SFX04_广场人群惊恐尖叫逃散", "sfx_04_square_panic.mp3",
     "Realistic outdoor crowd panic sound effect: sudden collective shocked gasps, panicked distant screams and chaotic scattered footsteps running across a stone town square, cold wind, no music."),
    ("SFX05_防盗木门重重关上", "sfx_05_door_slam.mp3",
     "Realistic indoor film foley: heavy solid wooden front house door slamming shut forcefully with a loud resonant thud and sharp metallic door latch click in a quiet dark living room, no music."),
    ("SFX06_汤勺轻放与木椅自行拖滑", "sfx_06_spoon_chair_scrape.mp3",
     "Spine-chilling quiet room cinema foley: dead silence, one delicate crisp clink of a metal spoon placed gently beside a ceramic soup bowl, two seconds of tense silence, then a slow, ominous, heavy wooden dining chair scraping loudly backwards across old creaky wooden floorboards with a gritty wood-on-wood screech, no music, no voices."),
]


def run_one(item):
    name, fname, prompt = item
    out_path = os.path.join(OUT_DIR, fname)
    if os.path.exists(out_path) and os.path.getsize(out_path) > 5000:
        print(f"[SKIP]  {name}", flush=True)
        return (name, True)
    for attempt in range(1, 4):
        node_name = name if attempt == 1 else f"{name}_r{attempt}"
        print(f"[START] {node_name}", flush=True)
        cmd = [
            "libtv", "node", "create", "-p", PROJ, "-t", "audio", node_name,
            "-s", "model=Seed Audio 1.5",
            "-s", "scene=Sound-Effect",
            "--prompt", prompt, "--run",
        ]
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
                print(f"[DONE]  {name} -> {os.path.getsize(out_path)//1024} KB", flush=True)
                return (name, True)
        print(f"[RETRY {attempt}] {name}: {(res.stderr or res.stdout)[:160]}", flush=True)
        time.sleep(3 * attempt)
    return (name, False)


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        res = list(ex.map(run_one, SFXS))
    ok = sum(1 for _, s in res if s)
    print(f"\nSFX SUMMARY: {ok}/{len(SFXS)} succeeded.")


if __name__ == "__main__":
    main()
