#!/usr/bin/env python3
"""
Sync guiling-film-workbench/data.js (120-shot v6 Pacing & Pauses Cut),
docs/《归零》完整电影剧本.txt, and docs/timeline_v6.json with exact v6 rhythm durations & pacing cues.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_JS = os.path.join(ROOT, "data.js")
TL_JSON = os.path.join(ROOT, "build_cinema_v6/timeline_v6.json")
SCRIPT_TXT = os.path.join(ROOT, "docs/《归零》完整电影剧本.txt")

raw = open(DATA_JS, encoding="utf-8").read()
data = json.loads(re.search(r"window\.STORYBOARD_DATA\s*=\s*(\{.*\});\s*$", raw, re.S).group(1))
tl = json.load(open(TL_JSON, encoding="utf-8"))

# Sum exact durations per shot id from timeline_v6 slides
dur_by_num = {}
mot_by_num = {}
for sl in tl["slides"]:
    b = sl.get("badge") or ""
    m = re.search(r"镜(\d{3})", b)
    if m:
        num = int(m.group(1))
        dur_by_num[num] = dur_by_num.get(num, 0.0) + sl["dur"]
        if sl.get("motion"):
            mot_by_num[num] = sl["motion"]

MOT_LABEL = {
    "in_soft": "缓推",
    "in_med": "慢逼近推镜",
    "out_soft": "缓拉",
    "out_med": "慢拉远",
}

PACING_HINTS = {
    12: "v6节奏：0.6–0.9s 急促连续甩切吹捧，制造浮夸吵闹感",
    15: "v6节奏：喧闹戛然而止 → 冷停 0.70s 静默 → 冷吐“虚伪。”再留 0.65s 余味",
    24: "v6节奏：明快吃饭过程（1.25s），与后两镜渐慢凝视拉开反差",
    25: "v6节奏：放慢聚焦舀正最后肉丸（1.65s），桌边留空盘",
    26: "v6节奏：温柔停留凝视肉丸（1.95s），再引出妈妈金句",
    29: "v6节奏：先彻底静默 1.95s 看妈妈微瞟“4” → 尾端 1.05s 跨场 J-Cut 起句",
    41: "v6节奏：红“0”炸开狠定 2.70s 缓推，让悲痛与恐怖砸透",
    43: "v6节奏：穿窗慢拉远拉长至 3.20s，哭声化冷风 L-Cut 拖入清晨空床",
    45: "v6节奏：街景平静先稳 2.00s → 下一镜尖叫 1.35s 突然炸裂",
    46: "v6节奏：1.35s 尖叫短促冲击 → 1.05s 奔逃乱切",
    48: "v6节奏：切入室内先静默 0.95s 缓冲，再开口自语“除了我……连邓恩太太也不喜欢我。”",
    49: "v6节奏：深夜脚步“缓—紧—骤惊”：空街俯拍缓压 2.40s → 脚步 1.00s → 惊坐 0.85s",
    58: "v6节奏：对视压迫拉长至 2.35s，落字“你其实讨厌他”瞬间才引爆急促乱切！",
    61: "v6节奏：0.70–0.90s 急促奔逃快切，打出广场失控灾难感",
    74: "v6节奏：双亮“2”温暖定格 2.35s 缓推，让下一场毁灭更扎心",
    81: "v6节奏：1.75s 急促拍门收紧节奏",
    82: "v6节奏：门内紧抱窒息停顿 2.50s 缓推",
    83: "v6节奏：🔥 小静音卡点 2：零台词拉长至 3.30s 死寂特写，贴耳听西奥心碎咽口水",
    86: "v6节奏：1.00s 重摔门短促硬击 → 下一镜靠门诡异长喘 2.30s",
    92: "v6节奏：🔥 死寂窒息 5.50s：红“0”炸开定格 3.00s 缓推 ＋ 少年惊呆 2.50s，憋足呼吸再痛哭！",
    93: "v6节奏：红光映脸呆滞 2.50s 死寂停顿，零旁白",
    98: "v6节奏：摸空床悲伤思念拉长至 3.30s 缓推，随后断乐惊觉不对",
    101: "v6节奏：❄️ 无台词视觉反差拉长至 3.60s 慢拉远硬扛寒意（妈妈空床 vs 头顶亮黄“1”）",
    104: "v6节奏：深夜失神低语“为什么……”后重停 1.00s",
    106: "v6节奏：🔥 静音卡点 5：放勺“叮”后死寂冻结整整 2.75s，精准卡死下一帧刺耳拉椅声！",
    107: "v6节奏：2.30s 无毛纯黑暗影走近拉椅（精准贴合 SFX 06 拖椅峰值）",
    109: "v6节奏：0.85s 惊悸极短抬头，瞬间点燃指数加速快切！",
    110: "⚡ 指数加速回闪 1/9（0.55s）→ 逐镜飙速至 0.18s 电击闪现！",
    119: "💥 重击炸点砸回现实 → 3.20s 耳鸣死寂缓推定格（无毛纯黑暗影端坐对面）",
    120: "😱 压轴 2.70s 慢逼近推镜：非人低笑气息＋震撼重击刀切纯黑，再留 1.10s 绝对纯黑无字静默！",
}

for s in data["shots"]:
    sid = s["id"]
    if sid in dur_by_num:
        s["duration"] = round(dur_by_num[sid], 2)
    if sid in PACING_HINTS:
        s["noteHint"] = PACING_HINTS[sid]
    elif sid in mot_by_num and "缓推" not in (s.get("noteHint") or "") and "慢拉" not in (s.get("noteHint") or ""):
        lbl = MOT_LABEL[mot_by_num[sid]]
        old_h = (s.get("noteHint") or "").strip()
        s["noteHint"] = f"{old_h}｜长停顿{lbl}" if old_h else f"长停顿{lbl}"
    # Update flashback descriptions with exact new exponential durations (#110-#118)
    if 110 <= sid <= 118 and sid in dur_by_num:
        s["desc"] = re.sub(r"（[0-9.]+s）", f"（{dur_by_num[sid]:.2f}s）", s["desc"])

total_s = round(tl["total_dur"], 2)
mins = int(total_s // 60)
secs = int(round(total_s - mins * 60))

data["meta"]["dataVersion"] = "v6_pacing_cut"
data["meta"]["totalShots"] = len(data["shots"])
data["meta"]["demoVideo"] = "guiling_cinema_v6.mp4"
data["meta"]["demoVersions"] = [
    {"file": "guiling_cinema_v6.mp4", "label": f"v6 最新电影节奏呼吸版（{mins}分{secs:02d}秒 · 急停反差＋长镜停顿微推＋指数快切）"},
    {"file": "guiling_cinema_v5.mp4", "label": "v5 120镜表片合一对照版（4分29秒）"},
    {"file": "guiling_cinema_v4.mp4", "label": "v4 导演重构版（4分38秒）"},
    {"file": "guiling_cinema_v3.mp4", "label": "v3 惊悚快切对照版（5分21秒）"},
    {"file": "guiling_cinema_v2.mp4", "label": "v2 极简去旁白对照版（4分55秒）"},
    {"file": "guiling_fine_v1.mp4",   "label": "v1 初版完整旁白精细版（5分12秒）"},
]
data["meta"]["subtitle"] = (
    f"4:3 复古电影画幅｜120 镜 v6 节奏呼吸精修版（{mins}分{secs:02d}秒）· 急慢反差 · 情感长停顿 · 22 处克制微推拉 · 指数加速终局"
)

header = "// 《归零》 120 镜 v6 电影节奏与呼吸停顿精修版批改工作台数据\nwindow.STORYBOARD_DATA = "
with open(DATA_JS, "w", encoding="utf-8") as f:
    f.write(header + json.dumps(data, indent=2, ensure_ascii=False) + ";\n")

# Sync TXT screenplay with exact v6 durations & pacing remarks
lines = [
    "======================================================================",
    "                         电影短片剧本：《归零》",
    f"        （v6 电影节奏呼吸版 · 12 场 / 120 镜 · 总长 {mins} 分 {secs:02d} 秒）",
    "======================================================================",
    "画幅与影调：4:3 复古电影画幅，35mm 胶片实拍质感；低饱和冷灰绿室外 + 琥珀暖光家常室内",
    "节奏与呼吸设计：急慢强反差剪辑（快切 0.18s–0.90s vs 情绪长停顿 2.50s–3.60s）＋ 22 处克制缓慢推拉 ＋ 终局 1.10s 纯黑静默留白",
    "怪物视觉铁律：两米纯黑浓墨/凝实暗影状非人黑影，彻底光滑无毛，边缘仅伴极淡微烟，绝无兽毛、长发与兽爪",
    "",
]
cur_act = None
for s in data["shots"]:
    if s["act"] != cur_act:
        cur_act = s["act"]
        lines.append("----------------------------------------------------------------------")
        lines.append(f"【{cur_act}】")
        lines.append("----------------------------------------------------------------------")
    lines.append(f"镜 {s['id']:03d}（{s['duration']:.2f}s）｜画面：{s['desc']}")
    if s["line"]:
        for ln in s["line"].splitlines():
            lines.append(f"    台词：{ln}")
    if s["noteHint"]:
        lines.append(f"    节奏/声音备注：{s['noteHint']}")
    lines.append("")

with open(SCRIPT_TXT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

# Copy sanitized timeline_v6.json into docs/
san_tl = {
    "total_dur": round(tl["total_dur"], 3),
    "total_shots": len(data["shots"]),
    "beat_times": {k: [round(v[0], 3), round(v[1], 3)] for k, v in tl["beat_times"].items()},
    "slides": [
        {
            "slide_idx": sl["slide_idx"],
            "beat": sl["beat"],
            "shot": sl["shot"],
            "badge": sl.get("badge"),
            "motion": sl.get("motion"),
            "t0": round(sl["t0"], 3),
            "t1": round(sl["t1"], 3),
            "dur": round(sl["dur"], 3),
        }
        for sl in tl["slides"]
    ],
}
with open(os.path.join(ROOT, "docs/timeline_v6.json"), "w", encoding="utf-8") as f:
    json.dump(san_tl, f, indent=2, ensure_ascii=False)

print(f"Synced v6 data.js & TXT! shots={len(data['shots'])}, total_dur={total_s:.2f}s ({mins}m{secs:02d}s)")
