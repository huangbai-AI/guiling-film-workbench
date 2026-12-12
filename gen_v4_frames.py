#!/usr/bin/env python3
"""
Generate the 14 brand-new / redrawn 4:3 Cinema v4 storyboard frames + 1 Cafeteria spatial anchor map
on LibTV canvas 8f26707594ce426196b051206d4fdd11 using our locked 2K setting assets.
"""
import concurrent.futures
import json
import os
import subprocess
import time
import urllib.request

PROJ = "8f26707594ce426196b051206d4fdd11"
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_FRAMES = os.path.join(ROOT, "assets/frames_v4")
OUT_SCENE = os.path.join(ROOT, "assets/char_scene")
os.makedirs(OUT_FRAMES, exist_ok=True)

# All Locked 2K Asset Node Keys
N = {
    "C01": "i-9z4FC0PVh8",  # 14yo hero
    "C02": "i-EZosFbrpGm",  # 48yo mom
    "C03": "i-JU8VbdvvgE",  # zero trenchcoat man
    "C04": "i-Y8B0RmB1vJ",  # 14yo Theo (masked)
    "C05": "i-1LlwcamAeR",  # Mr Dunn
    "C06": "i-29EPEPfpsv",  # Mrs Dunn (masked)
    "C07": "i-5GXc33y3IR",  # Mayor 50yo
    "SC01": "i-hTVo6d6M7x", # town street & bus stop
    "SC02": "i-7uWVyifEHA", # morning empty bed
    "SC03": "i-qPiNiohdiy", # school cafeteria
    "SC04": "i-5wBlz2UAMP", # clean home dining table
    "SC05": "i-V56yHppROg", # neighbor houses & curtains
    "SC06": "i-mzinRTD543", # night street overhead
    "SC07": "i-Sn3p4vaztK", # night bedroom window
    "SC08": "i-YjfonKhRMx", # autumn long street
    "SC09": "i-YGqhulTT8e", # home porch dusk
    "SC10": "i-nuanaqkMzy", # dim living room
    "SC11": "i-Ywxu7XAarI", # mom empty bed doorway
    "SC12": "i-IgKLtck99y", # school hallway lockers
    "SC13": "i-XxuUQde3DO", # Dunn home sickbed bedroom
    "SC14": "i-VCOxEC621V", # Town Hall clocktower square
    "P01": "i-FX0OtmjhQV",  # soup bowl small meatball
    "P02": "i-LHjvfiECsF",  # Mrs Dunn glasses
    "P03": "i-GUKoD5yR9b",  # kraft cookie box
    "P04": "i-JR9a4PR8C6",  # wooden chair legs on floor
}


def ref(k):
    return f"{{{{Node {N[k]}}}}}"


STYLE = (
    "4:3复古电影单镜分镜画面，35mm电影胶片实拍质感，低饱和冷灰绿室外影调或家常琥珀暖光室内影调，"
    "细节集中在主体与视觉焦点，背景及大面积表面保持干净平整连续，绝不带参考图中的影棚灰底、三视图排版或灰色遮脸椭圆，"
    "绝无任何底部字幕、边框或水印。若画面包含头顶数字，悬浮在发顶约10cm处（主角为亮黄色，妈妈与镇民为冷白色，归零为刺眼猩红色）。"
)

# (node_name, out_path, res, refs, prompt)
JOBS = [
    (
        "V4_SC03_食堂全景站位锚点图",
        os.path.join(OUT_SCENE, "SC03_cafeteria_layout_anchor.jpg"),
        "2K",
        ["C01", "SC03"],
        f"{STYLE} 电影宽广高角度全景空间定位图：在{ref('SC03')}整排左侧大窗透进阴天光的复古学校食堂内部，清晰展示整个食堂的空间结构与餐桌排列——左侧紧靠高大玻璃窗最尽头靠前的独立木桌边，参考{ref('C01')}的14岁少年（头顶亮黄“1”）独自固定坐在靠窗第一张桌子的左侧位置；食堂中央与右侧大片长木桌坐满三五成群热络聊天的多族裔高中生（头顶冷白数字），空间位置关系一目了然，用于锁定全片食堂站位防止穿帮。"
    ),
    (
        "V4_012b_食堂甩镜运动模糊恭维",
        os.path.join(OUT_FRAMES, "v4_012b_whip_praise.jpg"),
        "1K",
        ["SC03"],
        f"{STYLE} 极具电影动感的高速甩镜（whip-pan）近景特写，带明显横向镜头运动模糊感：在{ref('SC03')}复古学校食堂长桌旁，一名刚落座的女生正笑得花枝乱颤，旁边穿棒球夹克的男生身体前倾夸张竖拇指热切赞美，周围几张略显僵硬讨好的笑脸交错入镜，头顶冷白色数字“9”“12”“7”随快速摇镜拖出轻微动态光影，营造浮夸虚伪的觥筹交错感。"
    ),
    (
        "V4_016b_同机位人群消散天色渐暗",
        os.path.join(OUT_FRAMES, "v4_016b_fade_alone_dusk.jpg"),
        "1K",
        ["C01", "SC03"],
        f"{STYLE} 诗意孤独的电影延时过渡中景：在{ref('SC03')}复古学校食堂左侧大窗旁，参考{ref('C01')}的14岁少年（头顶亮黄色“1”）依然稳稳坐在同一个窗边角落木桌前低头吃饭，清晰实焦不动；而他身旁和身后原本说笑喧闹的同学们正呈现出慢门长曝光般的半透明重影渐渐消散淡出，露出大片空荡无人的复古木椅，同时窗外天色已明显转暗泛出深冷暮蓝色，光影孤寂强烈。"
    ),
    (
        "V4_017b_亮黄1同构转场大特写",
        os.path.join(OUT_FRAMES, "v4_017b_matchcut_yellow1.jpg"),
        "1K",
        ["C01", "SC03"],
        f"{STYLE} 极简电影同构转场大特写：浅景深画面正中央，聚焦参考{ref('C01')}少年黑发头顶上方悬浮的那枚温暖耀眼的亮黄色自发光立体数字“1”，仅在画幅最底部带出一点点少年黑发发顶轮廓，背景完全虚化成柔和深暗暖灰光斑，构图居中干净，方便镜头从数字“1”拉远转场至童年记忆。"
    ),
    (
        "V4_022_丰盛暖灯家常晚餐",
        os.path.join(OUT_FRAMES, "v4_022_rich_dinner.jpg"),
        "1K",
        ["C01", "C02", "SC04", "P01"],
        f"{STYLE} 极其温馨丰盛的暖琥珀灯光餐桌中全景：在{ref('SC04')}家中老式木屋餐厅里，复古琥珀玻璃吊灯暖光倾洒在铺满丰盛家常晚饭的旧木餐桌上——桌上摆着三四盘热气腾腾的色泽诱人家常炒菜、炖菜、一盆青菜与米饭，以及参考{ref('C01')}少年（头顶亮黄“1”）面前那碗参考{ref('P01')}装满汤面和好几颗小巧3cm家常肉丸的陶瓷大碗；对面参考{ref('C02')}的48岁妈妈（米白针织开衫浅灰围裙，头顶冷白“4”）刚端上一盘热菜笑着招呼他趁热吃，满屋烟火气与爱意。"
    ),
    (
        "V4_027_少年郑重享用最后肉丸微笑",
        os.path.join(OUT_FRAMES, "v4_027_enjoy_meatball.jpg"),
        "1K",
        ["C01", "SC04", "P01"],
        f"{STYLE} 细腻动人的暖光近景特写：在{ref('SC04')}琥珀玻璃吊灯柔和暖光下，参考{ref('C01')}的14岁少年（头顶亮黄“1”）双手微带郑重地用勺子/叉子把碗里留到最后的那颗3厘米小巧家常肉丸轻轻送入口中，他微微闭上眼睛细细品尝，平时总是冷漠紧绷的脸上终于浮现出一丝真实、松弛、孩子般满足的微微浅笑，画面极致温暖动人。"
    ),
    (
        "V4_042_邓恩家穿窗拉远至冷清街道",
        os.path.join(OUT_FRAMES, "v4_042_pullout_street.jpg"),
        "1K",
        ["C06", "SC05"],
        f"{STYLE} 哀伤克制的室外大远景拉镜：黄昏铅灰阴云笼罩的{ref('SC05')}冷清小镇街道外，镜头从高处缓缓拉远，透过二楼一扇微亮着惨白冷光的木屋卧室窗户，隐约可见室内头顶闪烁着微弱暗红“0”的老妇人剪影正伏在床边紧紧抱着老伴，窗外冷清寂静的街道空无一人，秋风萧瑟压抑。"
    ),
    (
        "V4_046_街头女镇民红0惊恐尖叫",
        os.path.join(OUT_FRAMES, "v4_046_woman_scream0.jpg"),
        "1K",
        ["SC01"],
        f"{STYLE} 充满冲击力的电影近景特写：在阴沉冷灰的{ref('SC01')}小镇主街人行道上，一位35岁左右穿浅驼色风衣的女镇民猛然僵停仰头，她头顶上方骤然炸亮一个刺眼猩红发光数字“0”，暗红冷光映亮她惊骇扭曲的眉眼，她双手捂住脸颊张大嘴发出撕心裂肺的绝望尖叫；后景中数名原本正常行走的镇民脸色煞白惊慌失措、开始仓皇四散奔逃。"
    ),
    (
        "V4_047_主角在家隔窗望乱街回头失落",
        os.path.join(OUT_FRAMES, "v4_047_home_window_look.jpg"),
        "1K",
        ["C01", "SC01", "SC10"],
        f"{STYLE} 极富层次感的内外景隔窗中近景：在{ref('SC10')}昏暗安静的自家客厅窗户内侧，前景参考{ref('C01')}的14岁少年（头顶稳稳亮着亮黄色“1”）刚从窗外收回目光微微回过头，黑框眼镜后的眼神藏着掩饰不住的淡淡失落与孤寂；透过他身旁洁净的白框玻璃窗，清晰可见窗外{ref('SC01')}阴沉街道上远去奔逃、乱作一团的镇民们。"
    ),
    (
        "V4_060b_广场大片红0爆发人群奔逃全景",
        os.path.join(OUT_FRAMES, "v4_060b_square_chaos_wide.jpg"),
        "1K",
        ["SC14"],
        f"{STYLE} 末日崩塌感史诗中全景：黄昏冷蓝暮色下的{ref('SC14')}红砖市政厅钟楼广场彻底失控，数十名镇民头顶接二连三炸开大片刺眼血红色发光数字“0”，惊恐的人群推搡哭喊着向四周仓皇奔逃散开，枯黄秋叶随奔跑脚步漫天卷起，秩序荡然无存，无任何人物特写或文字干扰。"
    ),
    (
        "V4_062_奔跑动态中惊觉妈妈头顶剩1",
        os.path.join(OUT_FRAMES, "v4_062_mom_run_1.jpg"),
        "1K",
        ["C01", "C02", "SC14"],
        f"{STYLE} 紧张手持跟拍动态中近景（带轻微奔跑动态虚化背景）：在黄昏暮色混乱奔逃的{ref('SC14')}广场街边，参考{ref('C02')}的48岁妈妈（穿米白针织开衫，未系围裙，脸色煞白满眼惊惶）正拉着参考{ref('C01')}的14岁少年（头顶亮黄“1”）仓皇狂奔；少年在奔跑中骤然偏过头惊愕望向妈妈上方——清晰聚焦到急促奔跑的妈妈头顶，原本的“4”此刻已只剩一枚孤零零、摇摇欲坠的冷白色“1”！"
    ),
    (
        "V4_079_西奥在房门外敲门红眼求助",
        os.path.join(OUT_FRAMES, "v4_079_theo_knock_door.jpg"),
        "1K",
        ["C04", "SC09"],
        f"{STYLE} 令人心碎的门外近景特写：深秋黄昏浓重冷雾笼罩的{ref('SC09')}白色木屋门廊上，深绿色实木入户门已被从里面重重拉上仅留一道窄缝（或紧闭），参考{ref('C04')}的14岁栗棕卷发少年西奥（穿砖红毛衣，头顶亮着冷白“2”）红着湿润眼眶焦急地抬起右手用力敲击门板，身体紧贴门框绝望而急切地冲门内大声求助，冷雾衬得他极其孤立无助。"
    ),
    (
        "V4_080_门内妈妈紧抱少年少年一脸茫然",
        os.path.join(OUT_FRAMES, "v4_080_mom_hug_dazed.jpg"),
        "1K",
        ["C01", "C02", "SC10"],
        f"{STYLE} 窒息压抑的门内昏暗中近景：在{ref('SC10')}紧闭的深色入户门内侧昏暗玄关里，脸色惨白发抖的参考{ref('C02')}48岁妈妈（头顶冷白“1”）背靠门板，双臂发颤却死死紧紧抱住参考{ref('C01')}的14岁少年（头顶亮黄“2”）不让他靠近房门；被紧紧困在妈妈怀里的少年双手垂在身侧，脸色僵白、黑框眼镜后的双眼睁得大大的，满脸错愕、茫然无措、一时完全说不出话。"
    ),
    (
        "V4_096_清晨空床旁低头难过思念妈妈",
        os.path.join(OUT_FRAMES, "v4_096_grief_empty_bed.jpg"),
        "1K",
        ["C01", "SC11"],
        f"{STYLE} 极度悲伤克制的清晨冷光中近景：苍白清冷的清晨天光洒进{ref('SC11')}妈妈的空卧室，参考{ref('C01')}的14岁少年走到凌乱掀开的空床边，微垂着头（尚未抬头看头顶，头顶数字暂不入画或居边缘），苍白的手轻轻搭在妈妈昨晚睡过的凌乱棉被被角上，黑框眼镜后眼眶发红、蓄满悲痛与无尽的愧疚思念，空气死寂忧伤。"
    ),
    (
        "V4_109_终局怪物正脸微光眼眸诡异微笑",
        os.path.join(OUT_FRAMES, "v4_109_monster_smile.jpg"),
        "1K",
        ["SC04"],
        f"{STYLE} 令人毛骨悚然、极度克制的A24心理惊悚电影终极面部大特写：在{ref('SC04')}深夜浓稠如墨、几乎吞噬一切的漆黑餐桌对面阴影中，仅有下方桌面极其微弱的一缕琥珀余光勾勒出那庞大纯黑非人暗影怪物的头部与宽阔肩颈轮廓；极暗近黑的面孔完全隐匿在深黑雾影里（不画廉价骷髅或血腥怪兽，保持深邃未知的纯黑阴影质感），唯有黑暗正中亮着两点细小冰冷的反光眼眸死死直视镜头，而在暗影下方嘴部位置，极其克制、微微勾起一抹清晰可辨、令人脊背发凉的诡异上扬微笑弧度。"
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


def run_one(item):
    name, out_path, res, refs, prompt = item
    if os.path.exists(out_path) and os.path.getsize(out_path) > 25000:
        print(f"[SKIP]  {name}", flush=True)
        return (name, True, out_path)
    for attempt in range(1, 4):
        node = name if attempt == 1 else f"{name}_r{attempt}"
        print(f"[START] {node} ({res}, refs={refs})", flush=True)
        cmd = [
            "libtv", "node", "create", "-p", PROJ, "-t", "image", node,
            "-s", "model=Lib Image 2.6 Fast",
            "-s", "modeType=image2image",
            "-s", "ratio=4:3",
            "-s", f"resolution={res}",
            "-s", "quality=high",
            "-s", "output_format=jpeg",
        ]
        for r in refs:
            cmd += ["--left", N[r]]
        cmd += ["--prompt", prompt, "--run"]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        url = extract_url(proc.stdout) if proc.returncode == 0 else None
        if url:
            urllib.request.urlretrieve(url, out_path)
            print(f"[DONE]  {name} -> {os.path.getsize(out_path)//1024} KB", flush=True)
            return (name, True, out_path)
        err = (proc.stderr or proc.stdout).strip()[:180]
        print(f"[RETRY {attempt}] {name}: {err}", flush=True)
        time.sleep(3 * attempt)
    return (name, False, out_path)


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(run_one, JOBS))
    ok = sum(1 for _, s, _ in results if s)
    print(f"\nV4 FRAMES SUMMARY: {ok}/{len(JOBS)} succeeded.")
    for n, s, _ in results:
        if not s:
            print(f"  FAILED: {n}")


if __name__ == "__main__":
    main()
