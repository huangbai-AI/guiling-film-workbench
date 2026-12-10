#!/usr/bin/env python3
"""Generate 6 segmented cinema BGM tracks for 《归零》 on LibTV canvas 8f26707594ce426196b051206d4fdd11."""
import concurrent.futures
import json
import os
import subprocess
import urllib.request

PROJ = "8f26707594ce426196b051206d4fdd11"
OUT_DIR = "/Users/a1/.gemini/antigravity/scratch/guiling-film-workbench/assets/bgm"
os.makedirs(OUT_DIR, exist_ok=True)

BGMS = [
    (
        "BGM01_怪诞友善拨弦序幕",
        "bgm_01_quirky_town.mp3",
        "Instrumental only, strictly no vocals, no lyrics, no humming. Quirky dark fairytale psychological mystery film score, 96 BPM, inspired by Wes Anderson meets A24 thriller. Crisp, bouncy rhythmic pizzicato cello and double bass plucks paired with playful yet subtly uncanny staccato wooden marimba and muted high piano plinks, giving a superficially cheerful friendly small-town rhythm with an eerie undertone. Clean mid-frequency space for narration."
    ),
    (
        "BGM02_暖灯孤寂木吉他",
        "bgm_02_warm_home.mp3",
        "Instrumental only, strictly no vocals, no lyrics, no humming. Intimate indie cinema chamber score, 74 BPM. Gentle fingerpicked warm acoustic guitar and soft vintage felt piano chords, bittersweet solitary warmth with a faint, delicate low cello undertone in the shadows. Cozy home dinner feeling yet subtly fragile, clean mid-frequency space for voiceover."
    ),
    (
        "BGM03_多米诺骨牌寒潮",
        "bgm_03_domino_dread.mp3",
        "Instrumental only, strictly no vocals, no lyrics, no choir. Freezing psychological thriller chamber film score, 64 BPM. Tense, creeping low cello sustained bows, subtle slow heartbeat sub-bass pulse, sparse dissonant icy violin harmonics building dread and neighborhood paranoia without getting overly loud. Clean space for voiceover narration."
    ),
    (
        "BGM04_九天微光少年原声",
        "bgm_04_nine_days_light.mp3",
        "Instrumental only, strictly no vocals, no lyrics, no humming. Coming-of-age indie film score, 102 BPM. Bright, genuine, uplifting warm fingerpicked acoustic guitar, light gentle brush rhythm, and sunlit airy strings expressing rare teenage friendship and relief riding bicycles on an autumn street. Warm, crisp, never overpowering voiceover."
    ),
    (
        "BGM05_门廊失控与悲怆大提琴",
        "bgm_05_porch_tragic_cello.mp3",
        "Instrumental only, strictly no vocals, no lyrics, no humming. Dramatic prestige film score, 62 BPM. Opens with 25 seconds of urgent, nervous staccato string tension and uneasy low pulse, then transitions into a deeply heartbreaking, weeping solo cello lament with sparse melancholic piano notes. Raw emotional weight, clean mid-frequency space."
    ),
    (
        "BGM06_空城极寒与暗影终局",
        "bgm_06_empty_town_finale.mp3",
        "Instrumental only, strictly no vocals, no lyrics, no humming. Spine-chilling A24 horror-thriller finale score, 50 BPM. First half features desolate, freezing high-register glassy string harmonics over hollow cold air; second half gradually swells an ominous, oppressive deep sub-bass shadow drone that crawls right under the skin. Restrained, terrifying, leaves crisp space for whisper narration."
    ),
]


def run_one(item):
    name, fname, prompt = item
    out_path = os.path.join(OUT_DIR, fname)
    if os.path.exists(out_path) and os.path.getsize(out_path) > 50000:
        print(f"[SKIP]  {name}", flush=True)
        return (name, True)
    print(f"[START] {name}", flush=True)
    cmd = [
        "libtv", "node", "create", "-p", PROJ, "-t", "audio", name,
        "-s", "model=ElevenMusic V3",
        "-s", "scene=Music",
        "-s", "music_length_ms=60000",
        "-s", "force_instrumental=1",
        "--prompt", prompt,
        "--run",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"[FAIL]  {name}: {res.stderr[:200]}", flush=True)
        return (name, False)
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
        print(f"[FAIL]  {name}: no url", flush=True)
        return (name, False)
    urllib.request.urlretrieve(url, out_path)
    print(f"[DONE]  {name} -> {os.path.getsize(out_path)//1024} KB", flush=True)
    return (name, True)


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        res = list(ex.map(run_one, BGMS))
    ok = sum(1 for _, s in res if s)
    print(f"\nBGM SUMMARY: {ok}/{len(BGMS)} succeeded.")


if __name__ == "__main__":
    main()
