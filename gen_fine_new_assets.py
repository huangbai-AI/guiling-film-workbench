#!/usr/bin/env python3
"""Generate 4 new 2K setting assets (SC12, SC13, SC14, C07) + BGM07 (Town Hall panic) for the 108-shot Fine-Cut Edition."""
import concurrent.futures
import json
import os
import subprocess
import urllib.request

PROJ = "8f26707594ce426196b051206d4fdd11"
ROOT = "/Users/a1/.gemini/antigravity/scratch/guiling-film-workbench"

SCENE_CLEAN = (
    "严格完全空无一人，画面中绝无任何人物、行人、汽车、文字、字幕或悬浮数字。"
    "4:3 复古电影画幅，35mm 电影胶片写实质感，与欧美新英格兰老式木屋小镇风格高度统一。"
    "细节集中在建筑结构、材质边缘和视觉焦点，墙面、地面、天空与阴影等大面积区域保持干净、平整、连续，避免密集噪点、过度锐化、边缘光晕和假细节脏感。"
)

CHAR_STYLE = (
    "标准电影角色资产设定图，16:9 横向构图，干净均匀的浅灰白摄影棚背景。"
    "画面左侧占约45%宽度，为该角色清晰无遮挡的正脸与肩部大幅特写；"
    "画面右侧横向整齐排列同一角色的正面、正侧面、背面三幅全身小图。"
    "右侧正面与侧面全身小图中的面部均用简洁平整的纯中性浅灰色椭圆遮罩完全遮住（保留发型与耳朵轮廓，绝不露出小尺寸五官），背面全身图自然保持背面。"
    "真实人像摄影质感，保留自然皮肤纹理、细小不均毛孔与符合年龄的自然细纹，柔和侧向光，避免过度磨皮、塑料皮肤、蜡像感或任何文字标签。"
)

IMG_TASKS = [
    ("SC12_school_hallway_lockers", "4:3", os.path.join(ROOT, "assets/char_scene/SC12_school_hallway_lockers.png"),
     f"{SCENE_CLEAN} 欧美复古公立中学空旷走廊纵深中景。两侧排列着褪色灰绿色的老式金属学生储物柜，浅灰水磨石地板反着阴天高窗透进的清冷漫射自然光，天花板垂着复古白色玻璃球灯，压抑孤冷的校园日常空间。"),
    ("SC13_dunn_bedroom_sickbed", "4:3", os.path.join(ROOT, "assets/char_scene/SC13_dunn_bedroom_sickbed.png"),
     f"{SCENE_CLEAN} 阴天清冷安静的欧美老夫妇老式木屋卧室中景。靠墙摆着一张深胡桃木双人旧床，床铺整洁铺着素雅浅灰米色棉被与两个枕头，床头木柜上放着复古陶瓷台灯与几只素色玻璃药瓶和水杯，右侧白色薄纱木窗透入阴沉灰白天光，安静沉重却温馨居家。"),
    ("SC14_townhall_square", "4:3", os.path.join(ROOT, "assets/char_scene/SC14_townhall_square.png"),
     f"{SCENE_CLEAN} 阴云密布的欧美新英格兰复古小镇市政厅与钟楼广场低机位大全景。经典的红砖墙面、四根高大白色古典圆柱、宽阔的浅灰石台阶与屋顶高耸的白色尖顶复古钟楼，建筑前方是开阔平整的青石砖广场，周围点缀深秋暗绿与微黄树木，低饱和冷青灰厚重云层压顶。"),
    ("C07_mayor_50yo", "16:9", os.path.join(ROOT, "assets/char_scene/C07_mayor_50yo.png"),
     f"{CHAR_STYLE} 角色设定：52岁欧美白人中年男性（小镇镇长），梳理整齐微带灰白鬓角的短发，国字脸、眉间带疲惫与焦急皱纹。穿搭：剪裁合体的深海军蓝羊毛西装外套、白衬衫、酒红色素面领带、深灰西裤、擦亮的黑色牛津皮鞋。"),
]


def run_img(t):
    name, ratio, out, prompt = t
    print(f"[START IMG] {name}", flush=True)
    cmd = [
        "libtv", "node", "create", "-p", PROJ, "-t", "image", name,
        "-s", "model=Lib Image 2.6 Pro", "-s", f"ratio={ratio}",
        "-s", "resolution=2K", "-s", "quality=high", "-s", "output_format=png",
        "--prompt", prompt, "--run",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"[FAIL IMG] {name}: {res.stderr[:200]}", flush=True)
        return (name, None)
    url, nid = None, None
    for line in reversed(res.stdout.splitlines()):
        if line.strip().startswith("{"):
            obj = json.loads(line)
            nid = obj.get("nodeKey") or nid
            urls = (obj.get("data") or {}).get("url") or []
            if urls:
                url = urls[0]
                break
    if url:
        urllib.request.urlretrieve(url, out)
        print(f"[DONE IMG] {name} ({nid}) -> {os.path.getsize(out)//1024} KB", flush=True)
    return (name, nid)


def run_bgm07():
    out = os.path.join(ROOT, "assets/bgm/bgm_07_townhall_collapse.mp3")
    print("[START BGM] BGM07_市政厅广场恐慌脉冲", flush=True)
    cmd = [
        "libtv", "node", "create", "-p", PROJ, "-t", "audio", "BGM07_市政厅广场恐慌脉冲",
        "-s", "model=ElevenMusic V3", "-s", "scene=Music",
        "-s", "music_length_ms=60000", "-s", "force_instrumental=1",
        "--prompt", "Instrumental only, strictly no vocals, no lyrics, no choir. Prestige A24 psychological thriller score, 94 BPM. Urgent pulsing staccato low cello ostinato, relentless ticking clock percussion tension, gradually rising dissonant violin swells building collective paranoia and town-square panic collapse. Cinematic, intense yet leaving clean mid-frequency space for voiceover.",
        "--run",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    for line in reversed(res.stdout.splitlines()):
        if line.strip().startswith("{"):
            obj = json.loads(line)
            urls = (obj.get("data") or {}).get("url") or []
            if urls:
                urllib.request.urlretrieve(urls[0], out)
                print(f"[DONE BGM] BGM07 -> {os.path.getsize(out)//1024} KB", flush=True)
                return True
    print("[FAIL BGM] BGM07:", res.stderr[:200], flush=True)
    return False


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        img_futs = [ex.submit(run_img, t) for t in IMG_TASKS]
        bgm_fut = ex.submit(run_bgm07)
        for f in img_futs:
            print("RESULT:", f.result(), flush=True)
        print("BGM07:", bgm_fut.result(), flush=True)


if __name__ == "__main__":
    main()
