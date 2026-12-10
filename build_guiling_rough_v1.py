#!/usr/bin/env python3
"""
Build 《归零》 Round 1 Rough-Cut Static Cinema Film (4:3 1440x1080, 30fps, 0.00s drift)
with 41 rough-cut 4:3 storyboard frames, 《归零》 Title Card, brisk multi-voice VO,
and 6 segmented BGM tracks with dynamic sidechain ducking & 4 dramatic Silence Drops.
"""
import json
import math
import os
import struct
import subprocess
import wave
from PIL import Image, ImageDraw, ImageFont

ROOT = "/Users/a1/.gemini/antigravity/scratch/guiling-film-workbench"
FRAMES_DIR = os.path.join(ROOT, "assets/frames_hd")
VO_DIR = os.path.join(ROOT, "assets/vo")
BGM_DIR = os.path.join(ROOT, "assets/bgm")
WORK = os.path.join(ROOT, "build_rough_v1")
os.makedirs(WORK, exist_ok=True)

SR = 48000
FPS = 30
W, H = 1440, 1080  # True 4:3 Cinema HD!

FONT_PATHS = [
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
]
FONT_PATH = next((p for p in FONT_PATHS if os.path.exists(p)), None)

def get_font(size):
    return ImageFont.truetype(FONT_PATH, size) if FONT_PATH else ImageFont.load_default()

WHITE = (248, 250, 252, 255)
GOLD  = (255, 224, 130, 255)  # Dialogue highlight
CYAN  = (185, 228, 255, 255)  # Theo highlight

# (id, scene_badge, shot_num_or_None, vo_id_or_None, target_db, subtitle, sub_color, pre_pad, post_pad, fin, fout)
PLAN = [
    # S01 序幕（对标定稿前22秒＋片头）
    ("01", "S01 · 序幕 · 镜01", 1, "vo_01_hero", -17.5, "在这个镇上，每个人头顶都有一个数字。", WHITE, 0.25, 0.20, 0.35, 0.0),
    ("02", "S01 · 序幕 · 镜02", 2, "vo_02_hero", -17.5, "它代表着镇上有多少人喜欢你，所以这是你见过最友善的镇子。", WHITE, 0.15, 0.22, 0.0, 0.0),
    ("03", "S01 · 序幕 · 镜03", 3, "vo_03_hero", -17.5, "而一旦数字归零，就再也升不回去了。", WHITE, 0.18, 0.45, 0.0, 0.0),
    ("04", "S01 · 序幕 · 镜04", 4, "vo_04_hero", -17.5, "到了早上，你的床就空了，据说会有恐怖的东西来找你。", WHITE, 0.22, 0.50, 0.0, 0.0),
    ("05", "S01 · 序幕 · 镜05", 5, "vo_05_hero", -17.5, "而我头上的数字，一直都是 1。", WHITE, 0.20, 0.35, 0.0, 0.15),
    ("title", None, None, None, 0.0, None, WHITE, 3.00, 0.00, 0.10, 0.40),
    # S02 食堂独食
    ("06", "S02 · 食堂 · 镜06", 6, "vo_06_hero", -17.5, "七年来，我都是一个人吃午饭。", WHITE, 0.30, 0.22, 0.30, 0.0),
    ("07", "S02 · 食堂 · 镜07", 7, "vo_07_hero", -17.5, "但我从没害怕过，因为我知道，那一个是我妈。", WHITE, 0.15, 0.30, 0.0, 0.0),
    # S03 暖灯晚餐与肉丸伏笔
    ("08", "S03 · 晚餐 · 镜08", 8, "vo_08_hero", -17.5, "每天晚饭，我都留下最后一颗肉丸，她就笑着说：", WHITE, 0.20, 0.12, 0.0, 0.0),
    ("09", "S03 · 晚餐 · 镜09", 9, "vo_09_mom",  -18.5, "【妈妈】“你总是把最喜欢的留到最后。”", GOLD, 0.10, 0.40, 0.0, 0.0),
    ("10", "S03 · 晚餐 · 镜10", 10, "vo_10_hero", -17.5, "我哭着回家的时候，她就指着我的数字说：", WHITE, 0.16, 0.12, 0.0, 0.0),
    ("11", "S03 · 晚餐 · 镜11", 11, "vo_11_mom",  -18.5, "【妈妈】“别难过，有一个就够了。妈妈一直都在。”", GOLD, 0.10, 0.60, 0.0, 0.0),
    # S04 邓恩夫妇归零
    ("12", "S04 · 邓恩 · 镜12", 12, "vo_12_hero", -17.5, "直到上个月在公交站，邓恩先生突发意外走了。", WHITE, 0.25, 0.20, 0.0, 0.0),
    ("13", "S04 · 邓恩 · 镜13", 13, "vo_13_hero", -17.5, "邓恩太太真正喜欢她的只有老伴。他闭眼那一刻，她的数字变成了 0。", WHITE, 0.15, 0.35, 0.0, 0.0),
    ("14", "S04 · 邓恩 · 镜14", 14, "vo_14_hero", -17.5, "她一句话也没说，只是把他抱得更紧了。", WHITE, 0.18, 0.45, 0.0, 0.0),
    # S05 全镇减1与连锁崩塌
    ("15", "S05 · 崩塌 · 镜15", 15, "vo_15_hero", -17.5, "到了早上，她的床空了。可邓恩太太真心喜欢镇上几乎每一个人。", WHITE, 0.20, 0.22, 0.0, 0.0),
    ("16", "S05 · 崩塌 · 镜16", 16, "vo_16_hero", -17.5, "那天早上，全镇几乎每个人的数字都减了 1——除了我。连邓恩太太都不喜欢我。", WHITE, 0.16, 0.30, 0.0, 0.0),
    ("17", "S05 · 崩塌 · 镜17", 17, "vo_17_hero", -17.5, "镇上有 14 个人只靠她的 1 活着。当晚 14 张床空了，像多米诺骨牌，一周镇子空了一半。", WHITE, 0.16, 0.26, 0.0, 0.0),
    ("18", "S05 · 崩塌 · 镜18", 18, "vo_18_hero", -17.5, "害怕的人谁也喜欢不起来。傍晚，妈妈头顶的 4 掉得只剩 1——那是我给她的 1。", WHITE, 0.18, 0.45, 0.0, 0.20),
    # S06 深夜空街与窗外凝视
    ("19", "S06 · 深夜 · 镜19", 19, "vo_19_hero", -17.5, "从那晚起，每天半夜，都有个沉重的东西沿着我们这条街慢慢走着。", WHITE, 0.30, 0.30, 0.20, 0.0),
    ("20", "S06 · 深夜 · 镜20", 20, "vo_20_hero", -17.8, "奇怪的是，我头顶明明还是 1。", WHITE, 0.20, 0.25, 0.0, 0.0),
    ("21", "S06 · 深夜 · 镜21", 21, "vo_21_hero", -18.0, "可每天晚上，它都会在我窗外停很久。", WHITE, 0.25, 0.70, 0.0, 0.0),
    # S07 空食堂重逢与变2
    ("22", "S07 · 西奥 · 镜22", 22, "vo_22_hero", -17.5, "全镇人都在互相躲着的时候，同班的西奥坐到了我对面，他头顶也只剩下 1。", WHITE, 0.28, 0.18, 0.0, 0.0),
    ("23", "S07 · 西奥 · 镜23", 23, "vo_23_theo", -17.5, "【西奥】“现在连装友善的人都没了，坐一起吧，至少没那么吓人。”", CYAN, 0.12, 0.25, 0.0, 0.0),
    ("24", "S07 · 西奥 · 镜24", 24, "vo_24_hero", -17.5, "他说我一点都不装，让人踏实。那天中午，这辈子第一次，我头顶变成了 2。", WHITE, 0.16, 0.35, 0.0, 0.0),
    # S08 空街骑车九天微光
    ("25", "S08 · 九天 · 镜25", 25, "vo_25_hero", -17.5, "有九天，我头顶的数字一直是 2。", WHITE, 0.22, 0.22, 0.0, 0.0),
    ("26", "S08 · 九天 · 镜26", 26, "vo_26_hero", -17.5, "我这辈子第一次觉得，我不是只能靠妈妈活着的怪胎。", WHITE, 0.16, 0.38, 0.0, 0.0),
    # S09 门廊赶人与跌回1
    ("27", "S09 · 门廊 · 镜27", 27, "vo_27_hero", -17.5, "直到第十天傍晚，西奥送我到家门口。", WHITE, 0.22, 0.18, 0.0, 0.0),
    ("28", "S09 · 门廊 · 镜28", 28, "vo_28_mom_panic", -15.5, "【妈妈】“离我儿子远点！现在外面到处都是怪物，你别来害他！”", GOLD, 0.10, 0.30, 0.0, 0.0),
    ("29", "S09 · 门廊 · 镜29", 29, "vo_29_theo_sad", -18.2, "【西奥】“那你听阿姨的吧。”", CYAN, 0.25, 0.35, 0.0, 0.0),
    ("30", "S09 · 门廊 · 镜30", 30, "vo_30_hero", -17.5, "我连拦他一下的勇气都没有。他转身那一秒，我的数字变回了 1。", WHITE, 0.18, 0.45, 0.0, 0.0),
    # S10 客厅决裂与深夜紧拥
    ("31", "S10 · 决裂 · 镜31", 31, "vo_31_mom_fake", -18.3, "【妈妈】“别难过，那些外人都靠不住。有一个就够了，妈妈一直都在。”", GOLD, 0.25, 0.22, 0.0, 0.0),
    ("32", "S10 · 决裂 · 镜32", 32, "vo_32_hero_yell", -14.2, "【我（嘶吼）】“够了！我不想永远只有一个！是你把他赶走的！我恨你！”", WHITE, 0.12, 0.55, 0.0, 0.0),
    ("33", "S10 · 决裂 · 镜33", 33, "vo_33_hero_shock", -17.5, "话出口的那一秒，我是真心的。她头顶最后的 1，变成了 0。", WHITE, 0.25, 0.65, 0.0, 0.0),
    ("34", "S10 · 决裂 · 镜34", 34, "vo_34_hero_cry", -17.5, "我整晚都在说对不起。她一句话也没说，只是把我抱得更紧了。", WHITE, 0.25, 0.70, 0.0, 0.35),
    # S11 清晨空床与半月空城
    ("35", "S11 · 反转 · 镜35", 35, "vo_35_hero", -17.5, "到了早上，她的床空了。", WHITE, 0.40, 0.45, 0.25, 0.0),
    ("36", "S11 · 反转 · 镜36", 36, "vo_36_hero", -17.5, "上面还是 1。她拼命锁住我只是怕丢掉我给的 1——原来我妈从来就没喜欢过我。", WHITE, 0.20, 0.55, 0.0, 0.0),
    ("37", "S11 · 空城 · 镜37", 37, "vo_37_hero", -17.5, "又过了半个月，我走遍了镇上每一户人家，一个人都不剩了。可我的数字，还是写着 1。", WHITE, 0.25, 0.55, 0.0, 0.20),
    # S12 最后一颗肉丸与终局真相
    ("38", "S12 · 终局 · 镜38", 38, "vo_38_hero", -17.5, "那天晚上，我把碗吃光，下意识留下了最后一颗肉丸。", WHITE, 0.35, 0.45, 0.20, 0.0),
    ("39", "S12 · 终局 · 镜39", 39, "vo_39_hero", -17.5, "然后桌子对面，我妈妈的椅子，自己往后滑开了。", WHITE, 0.25, 0.85, 0.0, 0.0),
    ("40", "S12 · 终局 · 镜40", 40, "vo_40_hero", -17.5, "我终于知道，全镇人的床都空了，为什么只有我还留在这儿。", WHITE, 0.25, 0.25, 0.0, 0.0),
    ("41", "S12 · 终局 · 镜41", 41, "vo_41_mom_echo", -17.0, "【妈妈（回响）】“你总是把最喜欢的，留到最后。”", GOLD, 0.15, 0.20, 0.0, 0.0),
    ("end", None, None, None, 0.0, None, WHITE, 2.20, 0.00, 0.0, 0.35),
]


def wrap_cn(text, max_chars=28):
    if len(text) <= max_chars:
        return [text]
    # Split nicely near midpoint on punctuation if possible
    mid = len(text) // 2
    best = None
    for off in range(0, 9):
        for pos in (mid + off, mid - off):
            if 0 < pos < len(text) - 1 and text[pos] in "，。！？——：；、":
                best = pos + 1
                break
        if best:
            break
    if not best:
        best = max_chars
    return [text[:best].strip(), text[best:].strip()]


def render_slide(item, idx):
    sid, badge, shot_num, _, _, subtitle, sub_color, *_ = item
    out_jpg = os.path.join(WORK, f"slide_{idx:03d}_{sid}.jpg")

    if sid == "title":
        img = Image.new("RGB", (W, H), (8, 10, 14))
        d = ImageDraw.Draw(img)
        f_title = get_font(124)
        f_sub = get_font(28)
        t1 = "归 零"
        b1 = d.textbbox((0, 0), t1, font=f_title)
        d.text(((W - (b1[2] - b1[0])) / 2, 395), t1, font=f_title, fill=(246, 248, 252))
        t2 = "剧本改编自网络"
        b2 = d.textbbox((0, 0), t2, font=f_sub)
        d.text(((W - (b2[2] - b2[0])) / 2, 560), t2, font=f_sub, fill=(160, 170, 185))
        img.save(out_jpg, quality=94)
        return out_jpg

    if sid == "end":
        img = Image.new("RGB", (W, H), (6, 8, 11))
        d = ImageDraw.Draw(img)
        f_end = get_font(30)
        t = "《归零》第一轮粗分镜静态版 · 完"
        b = d.textbbox((0, 0), t, font=f_end)
        d.text(((W - (b[2] - b[0])) / 2, 515), t, font=f_end, fill=(135, 148, 165))
        img.save(out_jpg, quality=94)
        return out_jpg

    src_jpg = os.path.join(FRAMES_DIR, f"shot_{shot_num:02d}.jpg")
    img = Image.open(src_jpg).convert("RGBA")
    iw, ih = img.size
    scale = max(W / iw, H / ih)
    nw, nh = int(round(iw * scale)), int(round(ih * scale))
    img = img.resize((nw, nh), Image.Resampling.LANCZOS)
    img = img.crop(((nw - W) // 2, (nh - H) // 2, (nw - W) // 2 + W, (nh - H) // 2 + H))

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)

    # Bottom gradient scrim
    for y in range(H - 220, H):
        a = int(195 * ((y - (H - 220)) / 220.0) ** 1.35)
        od.line([(0, y), (W, y)], fill=(0, 0, 0, a))

    # Top-left badge
    if badge:
        fb = get_font(22)
        bb = od.textbbox((0, 0), badge, font=fb)
        bw, bh = bb[2] - bb[0], bb[3] - bb[1]
        od.rounded_rectangle([28, 24, 28 + bw + 30, 24 + bh + 18], radius=7, fill=(12, 16, 24, 175), outline=(140, 155, 180, 100))
        od.text((43, 31), badge, font=fb, fill=(230, 236, 244, 240))

    # Centered cinema subtitles (1 or 2 clean lines)
    if subtitle:
        lines = wrap_cn(subtitle, max_chars=26)
        fs = get_font(34 if len(lines) == 1 else 31)
        line_h = 44
        base_y = H - 96 if len(lines) == 1 else H - 126
        for li, line in enumerate(lines):
            sb = od.textbbox((0, 0), line, font=fs)
            sw = sb[2] - sb[0]
            tx = (W - sw) / 2
            ty = base_y + li * line_h
            od.text((tx + 2, ty + 2), line, font=fs, fill=(0, 0, 0, 220))
            od.text((tx, ty), line, font=fs, fill=sub_color)

    Image.alpha_composite(img, ov).convert("RGB").save(out_jpg, quality=93)
    return out_jpg


def load_audio_stereo_f32(path):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-ar", str(SR), "-ac", "2", "-f", "s16le", "-"]
    raw = subprocess.check_output(cmd)
    n = len(raw) // 2
    ints = struct.unpack(f"<{n}h", raw)
    return [x / 32768.0 for x in ints]


def measure_rms_db(samples):
    if not samples:
        return -99.0
    sq_all = [x * x for x in samples]
    active = [s for s in sq_all if s > 0.0004]
    arr = active if len(active) > len(sq_all) * 0.15 else sq_all
    return 20.0 * math.log10(math.sqrt(sum(arr) / len(arr) + 1e-12))


def db_to_lin(db):
    return 10.0 ** (db / 20.0)


def write_wav_stereo(path, samples):
    out = bytearray(len(samples) * 2)
    pack_into = struct.pack_into
    for i, x in enumerate(samples):
        if x > 0.91:
            x = 0.91 + 0.07 * math.tanh((x - 0.91) / 0.15)
        elif x < -0.91:
            x = -0.91 + 0.07 * math.tanh((x + 0.91) / 0.15)
        v = max(-32767, min(32767, int(round(x * 32767.0))))
        pack_into("<h", out, i * 2, v)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(bytes(out))


def build():
    timeline = []
    cum_frames = 0
    vo_cache = {}
    voice_intervals = []

    for idx, item in enumerate(PLAN):
        sid, _, _, vo_id, target_db, _, _, pre_pad, post_pad, fin, fout = item
        slide_jpg = render_slide(item, idx)
        if vo_id:
            vo_path = os.path.join(VO_DIR, f"{vo_id}.mp3")
            samples = load_audio_stereo_f32(vo_path)
            cur_db = measure_rms_db(samples)
            gain = min(db_to_lin(target_db - cur_db), 4.5)
            samples = [x * gain for x in samples]
            vo_dur = (len(samples) // 2) / SR
            vo_cache[sid] = samples
            raw_dur = pre_pad + vo_dur + post_pad
        else:
            vo_dur = 0.0
            raw_dur = pre_pad + post_pad

        n_frames = max(1, int(round(raw_dur * FPS)))
        t0 = cum_frames / FPS
        t1 = (cum_frames + n_frames) / FPS
        if vo_id:
            voice_intervals.append((t0 + pre_pad, t0 + pre_pad + vo_dur))
        timeline.append({
            "id": sid, "slide_jpg": slide_jpg, "vo_id": vo_id,
            "pre_pad": pre_pad, "vo_dur": vo_dur, "frames": n_frames,
            "t0": t0, "t1": t1, "dur": t1 - t0, "fade_in": fin, "fade_out": fout
        })
        cum_frames += n_frames

    total_dur = cum_frames / FPS
    total_samples = int(round(total_dur * SR))
    shot_map = {e["id"]: (e["t0"], e["t1"]) for e in timeline}
    print(f"Total 4:3 frame-locked duration: {total_dur:.3f}s ({cum_frames} frames @ {FPS}fps)")

    with open(os.path.join(WORK, "timeline.json"), "w", encoding="utf-8") as f:
        json.dump({"total_dur": total_dur, "segments": timeline}, f, indent=2, ensure_ascii=False)

    # Voice master
    vo_buf = [0.0] * (total_samples * 2)
    for e in timeline:
        if not e["vo_id"]:
            continue
        samples = vo_cache[e["id"]]
        start_idx = int(round((e["t0"] + e["pre_pad"]) * SR)) * 2
        end_idx = min(len(vo_buf), start_idx + len(samples))
        for i in range(end_idx - start_idx):
            vo_buf[start_idx + i] += samples[i]
    write_wav_stereo(os.path.join(WORK, "voice_master.wav"), vo_buf)

    # Load & normalize 6 segmented BGMs
    bgm_map = {
        "B1": os.path.join(BGM_DIR, "bgm_01_quirky_town.mp3"),
        "B2": os.path.join(BGM_DIR, "bgm_02_warm_home.mp3"),
        "B3": os.path.join(BGM_DIR, "bgm_03_domino_dread.mp3"),
        "B4": os.path.join(BGM_DIR, "bgm_04_nine_days_light.mp3"),
        "B5": os.path.join(BGM_DIR, "bgm_05_porch_tragic_cello.mp3"),
        "B6": os.path.join(BGM_DIR, "bgm_06_empty_town_finale.mp3"),
    }
    bgms = {}
    for k, p in bgm_map.items():
        s = load_audio_stereo_f32(p)
        g = db_to_lin(-18.0 - measure_rms_db(s))
        bgms[k] = [x * g for x in s]
        print(f"Loaded {k}: {(len(s)//2)/SR:.2f}s")

    bgm_buf = [0.0] * (total_samples * 2)

    def place_bgm(k, t_start, t_end, track_offset=0.0, gain_db=-3.0, fade_in=0.8, fade_out=1.0):
        src = bgms[k]
        src_frames = len(src) // 2
        f0 = max(0, int(round(t_start * SR)))
        f1 = min(total_samples, int(round(t_end * SR)))
        if f1 <= f0:
            return
        off_f = int(round(track_offset * SR)) % src_frames
        base_g = db_to_lin(gain_db)
        fi_f = max(1, int(round(fade_in * SR)))
        fo_f = max(1, int(round(fade_out * SR)))
        dur_f = f1 - f0
        for i in range(dur_f):
            env = 1.0
            if i < fi_f:
                env *= (i / fi_f)
            if i > dur_f - fo_f:
                env *= ((dur_f - i) / fo_f)
            sf = (off_f + i) % src_frames
            g = base_g * env
            dst_i = (f0 + i) * 2
            src_i = sf * 2
            bgm_buf[dst_i] += src[src_i] * g
            bgm_buf[dst_i + 1] += src[src_i + 1] * g

    # ---- 6-Track Cinema BGM Architecture + 4 Dramatic Silence Drops ----
    # S01: BGM01 quirky pizzicato -> brief drop on red 0 -> punch into Title Card -> hard cut!
    place_bgm("B1", shot_map["01"][0], shot_map["03"][0] + 0.6, track_offset=0.0, gain_db=-2.5, fade_in=0.4, fade_out=0.4)
    place_bgm("B6", shot_map["04"][0] + 0.3, shot_map["04"][1] + 0.1, track_offset=35.0, gain_db=-2.5, fade_in=0.6, fade_out=0.4)
    place_bgm("B1", shot_map["05"][0], shot_map["title"][0] + 1.4, track_offset=18.0, gain_db=-1.8, fade_in=0.25, fade_out=0.6)

    # S02-S03: BGM02 warm acoustic guitar & piano
    place_bgm("B2", shot_map["06"][0] + 0.2, shot_map["11"][1] - 0.1, track_offset=0.0, gain_db=-2.5, fade_in=1.2, fade_out=0.35)

    # S04-S06: BGM03 freezing domino dread (hard cut from warm!) -> 🔥 Silence Drop #1 on Shot 21 window monster!
    place_bgm("B3", shot_map["12"][0], shot_map["20"][1] - 0.2, track_offset=0.0, gain_db=-2.5, fade_in=0.3, fade_out=0.9)

    # S07-S08: BGM04 warm sunlit teenage indie guitar!
    place_bgm("B4", shot_map["22"][0] + 0.3, shot_map["26"][1] - 0.2, track_offset=0.0, gain_db=-2.5, fade_in=1.0, fade_out=0.9)

    # S09-S10: BGM05 first half tense strings on porch (27-30) -> 🔥 Silence Drop #2 on 32-33 scream & red 0! -> BGM05 second half weeping cello on 34 embrace!
    place_bgm("B5", shot_map["27"][0] + 0.3, shot_map["31"][1] - 0.4, track_offset=0.0, gain_db=-2.5, fade_in=0.6, fade_out=0.6)
    place_bgm("B5", shot_map["34"][0], shot_map["34"][1] + 0.1, track_offset=29.0, gain_db=-1.2, fade_in=0.4, fade_out=0.7)

    # S11-S12: 🔥 Silence Drop #3 on 35 empty bed & early 36 -> BGM06 icy harmonics on late 36-37 -> 🔥 Silence Drop #4 on 38-39 meatball & sliding chair -> BGM06 sub-bass dread on 40-41 hard cut!
    place_bgm("B6", shot_map["36"][0] + 6.5, shot_map["37"][1] - 0.2, track_offset=0.0, gain_db=-3.5, fade_in=2.0, fade_out=0.9)
    place_bgm("B6", shot_map["40"][0] + 0.2, shot_map["41"][1] - 0.12, track_offset=29.0, gain_db=-0.5, fade_in=1.0, fade_out=0.10)

    # Smooth VO sidechain ducking (-5.2 dB under voice, blooms smoothly in pauses)
    duck_env = [1.0] * total_samples
    duck_gain = db_to_lin(-5.2)
    for ts, te in voice_intervals:
        a = max(0, int(round((ts - 0.15) * SR)))
        b = min(total_samples, int(round((te + 0.20) * SR)))
        for f in range(a, b):
            duck_env[f] = duck_gain
    alpha = 1.0 - math.exp(-1.0 / (0.16 * SR))
    cur = 1.0
    for f in range(total_samples):
        cur += alpha * (duck_env[f] - cur)
        bgm_buf[f * 2] *= cur
        bgm_buf[f * 2 + 1] *= cur

    write_wav_stereo(os.path.join(WORK, "bgm_master.wav"), bgm_buf)
    mix_wav = os.path.join(WORK, "master_audio.wav")
    write_wav_stereo(mix_wav, [vo_buf[i] + bgm_buf[i] for i in range(total_samples * 2)])

    # Frame-locked segment encode (4:3 1440x1080)
    seg_list = os.path.join(WORK, "segments.txt")
    seg_lines = []
    for idx, e in enumerate(timeline):
        seg_mp4 = os.path.join(WORK, f"seg_{idx:03d}_{e['id']}.mp4")
        vf = [f"scale={W}:{H},format=yuv420p"]
        if e["fade_in"] > 0:
            vf.append(f"fade=t=in:st=0:d={e['fade_in']:.2f}")
        if e["fade_out"] > 0:
            st = max(0.0, e["dur"] - e["fade_out"])
            vf.append(f"fade=t=out:st={st:.2f}:d={e['fade_out']:.2f}")
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-framerate", str(FPS), "-i", e["slide_jpg"],
            "-frames:v", str(e["frames"]),
            "-vf", ",".join(vf),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-r", str(FPS), "-video_track_timescale", "30000",
            seg_mp4
        ])
        seg_lines.append(f"file '{seg_mp4}'\n")
    with open(seg_list, "w", encoding="utf-8") as f:
        f.writelines(seg_lines)

    out_mp4 = os.path.join(ROOT, "guiling_rough_v1.mp4")
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", seg_list,
        "-i", mix_wav,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
        "-movflags", "+faststart",
        out_mp4
    ])

    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,duration", "-of", "json", out_mp4
    ]).decode())
    durs = {s["codec_type"]: float(s["duration"]) for s in probe["streams"]}
    drift = abs(durs.get("video", 0) - durs.get("audio", 0))
    print(f"SUCCESS -> {out_mp4}")
    print(f"Video={durs.get('video',0):.3f}s | Audio={durs.get('audio',0):.3f}s | Drift={drift:.4f}s")


if __name__ == "__main__":
    build()
