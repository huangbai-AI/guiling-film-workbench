#!/usr/bin/env python3
"""Generate Phase 1 missing 14 assets (3 characters + 7 scenes + 4 props) on LibTV canvas 8f26707594ce426196b051206d4fdd11."""
import concurrent.futures
import json
import os
import subprocess
import urllib.request

PROJ = "8f26707594ce426196b051206d4fdd11"
ROOT = "/Users/a1/.gemini/antigravity/scratch/guiling-film-workbench"

CHAR_STYLE = (
    "标准电影角色资产设定图，16:9 横向构图，干净均匀的浅灰白摄影棚背景。"
    "画面左侧占约45%宽度，为该角色清晰无遮挡的正脸与肩部大幅特写；"
    "画面右侧横向整齐排列同一角色的正面、正侧面、背面三幅全身小图，全身比例协调自然、体态挺拔。"
    "右侧正面与侧面全身小图中的面部均用简洁平整的纯中性浅灰色椭圆遮罩完全遮住（保留发型与耳朵轮廓，绝不露出小尺寸五官），背面全身图自然保持背面。"
    "真实人像摄影质感，保留角色原本五官、年龄、肤色和辨识特征；皮肤干净且有自然纹理，毛孔细小、分布不均且符合面部不同部位，细微面部绒毛，轻微自然肤色变化，符合角色年龄的自然细纹；眼睛清晰有自然反光，嘴唇保留细微纹理，眉毛、睫毛和发际线自然；柔和侧向影棚光展现面部轮廓与皮肤层次，高光克制，像未经磨皮的真实照片。"
    "避免过度磨皮、美颜滤镜、塑料皮肤、蜡像感、满脸油亮、过度锐化、重复均匀假毛孔、夸张皮肤纹理、任何文字标签或边框线。"
)

SCENE_CLEAN = (
    "严格完全空无一人，画面中绝无任何人物、行人、汽车、文字、字幕或悬浮数字。"
    "4:3 复古电影画幅，35mm 电影胶片写实质感，与欧美新英格兰老式木屋小镇风格高度统一。"
    "细节集中在建筑结构、材质边缘和视觉焦点，墙面、路面、天空、天花板与阴影等大面积区域保持干净、平整、连续，材质纹理符合物体真实尺度，光影柔和边缘自然，避免密集噪点、过度锐化、边缘光晕、过度做旧和假细节脏感。"
)

PROP_CLEAN = (
    "电影实拍道具特写设定图，4:3 复古电影画幅，35mm 胶片写实质感，画面中无人物、无文字、无水印。"
    "焦点精准落在道具主体上，背景自然浅景深柔和虚化，大面积桌面或背景保持干净平整连续，避免密集噪点、过度锐化与假细节脏感。"
)

TASKS = [
    # --- 3 Characters (16:9, 2K) ---
    {
        "name": "C04_theo_14yo",
        "out": os.path.join(ROOT, "assets/char_scene/C04_theo_14yo.png"),
        "ratio": "16:9",
        "prompt": (
            f"{CHAR_STYLE} 角色设定：14岁欧美白人清秀少年（西奥），微蓬松的自然栗棕色短卷发，温暖真诚的浅榛色眼睛，清瘦自然少年脸庞，轻微自然晒痕，表情温和带一丝淡笑。"
            "穿搭：温暖的砖红色粗针麻花圆领毛衣，内露一点米白棉质圆领边，深靛蓝复古直筒牛仔裤，做旧米白色低帮帆布鞋。"
        ),
    },
    {
        "name": "C05_mr_dunn_70yo",
        "out": os.path.join(ROOT, "assets/char_scene/C05_mr_dunn_70yo.png"),
        "ratio": "16:9",
        "prompt": (
            f"{CHAR_STYLE} 角色设定：70岁慈祥欧美白人老先生（邓恩先生），银白短发，脸颊和眼角有符合70岁年龄的自然柔和皱纹与和善眼神，干净剃须。"
            "穿搭：戴一顶经典深棕色羊毛呢报童帽，穿厚实的驼棕色毛呢翻领大衣，内搭浅米色针织毛衣与深格纹衬衫领，深灰色羊毛西裤，深棕色系带老式皮鞋。"
        ),
    },
    {
        "name": "C06_mrs_dunn_70yo",
        "out": os.path.join(ROOT, "assets/char_scene/C06_mrs_dunn_70yo.png"),
        "ratio": "16:9",
        "prompt": (
            f"{CHAR_STYLE} 角色设定：68岁慈爱热心的欧美白人老太太（邓恩太太），柔和蓬松的银白色微卷齐耳短发，架着一副纤细金丝金属框透明老花镜，眼角带温和笑纹，慈祥亲切。"
            "穿搭：柔和的淡灰紫色粗针织开衫，内搭米白色小碎花棉衬衫，深炭灰及踝羊毛半身长裙，舒适的深棕色低跟老式皮鞋。"
        ),
    },
    # --- 7 Empty Scenes (4:3, 2K) ---
    {
        "name": "SC04_home_dining_clean",
        "out": os.path.join(ROOT, "assets/char_scene/SC04_home_dining_clean.png"),
        "ratio": "4:3",
        "prompt": (
            f"{SCENE_CLEAN} 欧美老式美式木屋家中夜晚餐厅与厨房空景。深胡桃木墙板与老式木橱柜，正中一张厚重温润的旧原木长方形餐桌，桌面完全干净空置（绝不放任何盘子、食物或巨大肉丸），餐桌两侧对称摆放三把复古高背实木餐椅。"
            "餐桌正上方低垂一盏复古琥珀玻璃吊灯，投下柔和温暖的家常琥珀黄光池，将木桌面和椅背照亮，而厨房四周角落与远处老式煤气灶隐没在温柔克制的暗部阴影中；右侧墙面有一扇垂着白色半透明薄纱窗帘的木格窗，窗外是幽暗的夜色。"
        ),
    },
    {
        "name": "SC05_neighbor_houses_curtain",
        "out": os.path.join(ROOT, "assets/char_scene/SC05_neighbor_houses_curtain.png"),
        "ratio": "4:3",
        "prompt": (
            f"{SCENE_CLEAN} 阴天冷灰绿影调的欧美复古小镇住宅街侧景中全景。沿石板人行道排列着浅米白与灰蓝色的双层木质护墙板老房子，每栋房子带白色木柱小门廊、矮白色木栅栏和临街木格大窗（窗内挂着淡米色厚棉布窗帘，部分半拉、部分紧闭），冷清压抑、门户紧锁的安静气氛，低饱和冷灰阴天自然光。"
        ),
    },
    {
        "name": "SC06_night_street_overhead",
        "out": os.path.join(ROOT, "assets/char_scene/SC06_night_street_overhead.png"),
        "ratio": "4:3",
        "prompt": (
            f"{SCENE_CLEAN} 深夜死寂的欧美复古小镇笔直长街高机位俯拍纵深全景。街道两侧成排的双层美式白色与浅灰木屋所有窗户全部熄灯漆黑，门廊昏暗；空旷深灰微湿的柏油马路正中空无一物，仅左侧路边矗立一盏老式高杆惨白偏冷路灯，在空荡路面上投下一片孤寂冷清的苍白光圈与长长树影。整体深幽蓝黑色夜幕，极度压抑安静。"
        ),
    },
    {
        "name": "SC08_autumn_long_street",
        "out": os.path.join(ROOT, "assets/char_scene/SC08_autumn_long_street.png"),
        "ratio": "4:3",
        "prompt": (
            f"{SCENE_CLEAN} 深秋铅灰阴云下的欧美复古小镇笔直长街绝对对称大远景。宽阔笔直的灰白色柏油马路通向远方天际，两侧是整齐的美式木屋、白色矮栅栏和已染上秋意枯黄的高大阔叶树，路边与路面零星散落着几片干枯秋叶。整条长街空旷安静、低饱和冷灰与微黄秋叶的胶片电影色调，留出充足上方天空空间。"
        ),
    },
    {
        "name": "SC09_home_porch_dusk",
        "out": os.path.join(ROOT, "assets/char_scene/SC09_home_porch_dusk.png"),
        "ratio": "4:3",
        "prompt": (
            f"{SCENE_CLEAN} 黄昏微凉薄雾中的美式老式白色木屋前门廊中景。三阶旧木台阶通向带白色木栏杆的小门廊，门廊正中是一扇复古深绿色漆面木质入户门（配黄铜门把手与外侧带纱窗木框门），门旁墙上亮着一盏微弱暖黄色老式门廊壁灯。室外是冷青灰黄昏暮色与淡淡薄雾，门廊微弱暖光与外部冷雾形成压抑冷暖反差。"
        ),
    },
    {
        "name": "SC10_dim_living_room",
        "out": os.path.join(ROOT, "assets/char_scene/SC10_dim_living_room.png"),
        "ratio": "4:3",
        "prompt": (
            f"{SCENE_CLEAN} 傍晚转夜未开主灯的欧美老式木屋昏暗客厅与玄关内景中景。左侧可见紧闭的深色入户门内侧与玄关衣帽架，右侧是老式灰米色布艺旧沙发、旧木茶几、墙上挂着几幅褪色风景画框，角落矮柜上仅亮着一盏光线很弱的旧布罩暖黄台灯。整体光线极昏暗压抑，冷暗阴影与微弱暖光交错，窒息静谧的家庭室内空间。"
        ),
    },
    {
        "name": "SC11_mom_empty_bed_doorway",
        "out": os.path.join(ROOT, "assets/char_scene/SC11_mom_empty_bed_doorway.png"),
        "ratio": "4:3",
        "prompt": (
            f"{SCENE_CLEAN} 清晨惨白冷灰蓝光线下，从昏暗走廊正对一扇半敞开的白色旧木卧室门框向内望去的纵深构图。前景两侧是清晰的白色旧木门框与暗色走廊墙面，透过敞开的门洞清晰可见卧室内妈妈的双人老式胡桃木床：浅米灰棉被大幅向一侧凌乱掀开滑落床边、白色枕头中央留着清晰凹陷睡痕，床上空无一人；远处白纱窗透进惨白冷清的清晨天光。"
        ),
    },
    # --- 4 Core Props (4:3, 2K) ---
    {
        "name": "P01_soup_bowl_small_meatball",
        "out": os.path.join(ROOT, "assets/props/P01_soup_bowl_small_meatball.png"),
        "ratio": "4:3",
        "prompt": (
            f"{PROP_CLEAN} 俯斜45度近距特写：老旧温润的深胡桃木餐桌上，放在复古暖黄吊灯光圈正中一只家常素雅浅米白色老式陶瓷深汤碗。碗里的面条和青菜已吃干净，仅剩半碗温热清亮泛着微弱油花的家常清汤，清汤中央孤零零静躺着最后一颗非常普通、小巧的红烧家常小肉丸（直径约3厘米，乒乓球大小，绝不是巨大狮子头），汤面升起极轻一缕热气；碗边旧木桌上平放一把普通老式不锈钢圆汤勺。"
        ),
    },
    {
        "name": "P02_mrs_dunn_glasses",
        "out": os.path.join(ROOT, "assets/props/P02_mrs_dunn_glasses.png"),
        "ratio": "4:3",
        "prompt": (
            f"{PROP_CLEAN} 电影特写镜头：清晨惨白冷灰蓝光线透过卧室窗户斜照在一张深棕色旧木床头柜上，床头柜表面干净，正中央静静平放着一副摘下并半折叠的纤细复古金丝金属框老花镜，清澈镜片反射出窗外冷灰色的晨光，背景浅景深虚化可见一丝凌乱空床一角，孤寂冰冷。"
        ),
    },
    {
        "name": "P03_kraft_cookie_box",
        "out": os.path.join(ROOT, "assets/props/P03_kraft_cookie_box.png"),
        "ratio": "4:3",
        "prompt": (
            f"{PROP_CLEAN} 电影道具特写：置于复古木桌上的手工家常烤饼干小方盒，素色无任何文字与商标的温润牛皮纸翻盖小纸盒，盒口微开露出里面垫着烘焙油纸的几块金黄质朴手工巧克力豆曲奇饼干，盒身系着一圈简单的米白色棉麻细绳，柔和自然阴天黄昏光线。"
        ),
    },
    {
        "name": "P04_wooden_chair_floor_legs",
        "out": os.path.join(ROOT, "assets/props/P04_wooden_chair_floor_legs.png"),
        "ratio": "4:3",
        "prompt": (
            f"{PROP_CLEAN} 极低贴地机位电影特写：夜晚昏暗老式厨房里，深胡桃木餐桌下方被微弱琥珀吊灯余光映照的陈旧深色实木地板，聚焦在一把老式实木餐椅的后两条木质椅腿底部，椅腿旁的旧木地板上隐约可见细微磨损划痕，周围浓黑压抑阴影包围，紧张死寂氛围。"
        ),
    },
]


def run_one(t):
    print(f"[START] {t['name']}", flush=True)
    cmd = [
        "libtv", "node", "create", "-p", PROJ, "-t", "image", t["name"],
        "-s", "model=Lib Image 2.6 Pro",
        "-s", f"ratio={t['ratio']}",
        "-s", "resolution=2K",
        "-s", "quality=high",
        "-s", "output_format=png",
        "--prompt", t["prompt"],
        "--run",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return (t["name"], False, res.stderr.strip() or res.stdout.strip())
    # Parse last JSON line containing url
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
        return (t["name"], False, f"No URL in output: {res.stdout[-300:]}")
    os.makedirs(os.path.dirname(t["out"]), exist_ok=True)
    urllib.request.urlretrieve(url, t["out"])
    size_kb = os.path.getsize(t["out"]) // 1024
    print(f"[DONE]  {t['name']} -> {size_kb} KB", flush=True)
    return (t["name"], True, t["out"])


def main():
    # Run 4 concurrent workers so we finish all 14 cleanly without rate-limit spikes
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(run_one, t) for t in TASKS]
        for f in concurrent.futures.as_completed(futs):
            results.append(f.result())
    ok = [r for r in results if r[1]]
    bad = [r for r in results if not r[1]]
    print(f"\nSUMMARY: {len(ok)}/{len(TASKS)} succeeded, {len(bad)} failed.")
    for b in bad:
        print("FAILED:", b)


if __name__ == "__main__":
    main()
