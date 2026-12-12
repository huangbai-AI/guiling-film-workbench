#!/usr/bin/env python3
"""
Generate the 9 redrawn / new 4:3 Cinema v5 storyboard frames on LibTV canvas 8f26707594ce426196b051206d4fdd11
using only locked original 2K setting assets (avoiding multi-generation artifacts).
"""
import concurrent.futures
import json
import os
import subprocess
import time
import urllib.request

PROJ = "8f26707594ce426196b051206d4fdd11"
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_FRAMES = os.path.join(ROOT, "assets/frames_v5")
os.makedirs(OUT_FRAMES, exist_ok=True)

N = {
    "C01": "i-9z4FC0PVh8",  # 14yo hero
    "C02": "i-EZosFbrpGm",  # 48yo mom
    "SC04": "i-5wBlz2UAMP", # clean home dining table
    "SC06": "i-mzinRTD543", # night street overhead
    "SC11": "i-Ywxu7XAarI", # mom empty bed doorway
    "P01": "i-FX0OtmjhQV",  # soup bowl small meatball
    "P04": "i-JR9a4PR8C6",  # wooden chair legs on floor
}


def ref(k):
    return f"{{{{Node {N[k]}}}}}"


STYLE = (
    "4:3复古电影单镜分镜画面，35mm电影胶片实拍质感，低饱和冷灰绿室外影调或家常琥珀暖光室内影调，"
    "细节集中在主体与视觉焦点，背景及大面积表面保持干净平整连续，绝不带参考图中的影棚灰底、三视图排版或灰色遮脸椭圆，"
    "绝无任何底部字幕、边框、水印或无关霓虹数字。"
)

MONSTER_RULE = (
    "怪物严格设定为一团纯黑浓墨与凝实阴影构成的完全无毛人形黑影，体表平滑幽暗吸光，边缘仅伴极淡微散黑雾，"
    "绝对不要任何毛发、兽毛、长发、绒毛、逆光毛边、动物耳朵或兽爪。"
)

JOBS = [
    (
        "V5_024_丰盛餐桌大口吃饭过程",
        os.path.join(OUT_FRAMES, "v5_024_eating_dinner.jpg"),
        "1K",
        ["C01", "SC04", "P01"],
        f"{STYLE} 温馨真实的家常晚饭中近景：在{ref('SC04')}琥珀玻璃吊灯暖光笼罩的旧木餐桌前，"
        f"桌面上铺满多道热气腾腾的家常菜（红烧肉、番茄炒蛋、炒青菜、砂锅炖菜和米饭碗，均已吃掉一半，充满生活烟火气），"
        f"参考{ref('C01')}的14岁少年（深藏青夹克、黑框眼镜，发顶上方约10cm悬浮亮黄色自发光数字“1”）"
        f"正自然地拿着木筷子夹菜扒饭、大口吃着面前参考{ref('P01')}的青花瓷汤碗里的热汤面，表情放松惬意，清晰表现正在吃饭的过程。"
    ),
    (
        "V5_025_吃完满桌家常菜唯留最后肉丸",
        os.path.join(OUT_FRAMES, "v5_025_finished_last_meatball.jpg"),
        "1K",
        ["C01", "SC04", "P01"],
        f"{STYLE} 细节连贯的暖光俯微角近景：在{ref('SC04')}暖琥珀玻璃吊灯照亮的旧木餐桌上，"
        f"画面四周和桌面自然散落着四五个已经吃空或仅剩少量汤汁的陶瓷家常菜盘、空米饭碗和放下的木筷（绝不是空荡桌面只有一个碗）；"
        f"唯独桌面正中参考{ref('C01')}少年面前那只参考{ref('P01')}的青花瓷汤碗里，温热清汤中还仔细保留着最后一颗3厘米小巧家常肉丸，"
        f"少年低着头用老式银汤勺小心翼翼地把这颗最后的小肉丸轻轻舀拨到碗正中央。"
    ),
    (
        "V5_026_桌边留空盘少年专注凝视最后肉丸",
        os.path.join(OUT_FRAMES, "v5_026_stare_last_meatball.jpg"),
        "1K",
        ["C01", "SC04", "P01"],
        f"{STYLE} 细腻暖光正面近景：在{ref('SC04')}琥珀玻璃吊灯柔和暖光下，参考{ref('C01')}的14岁少年"
        f"（发顶上方约10cm悬浮亮黄色数字“1”）坐在餐桌前，低头认真而专注地望着面前参考{ref('P01')}青花瓷汤碗里留到最后的最后一颗3厘米小肉丸，嘴角带一丝孩子气的珍惜；"
        f"他面前旧木桌的左右两侧清晰保留着刚才吃完的几只空家常菜盘边缘、砂锅边角与放下的筷子，与丰盛晚饭完全连贯。"
    ),
    (
        "V5_050_无毛纯黑暗影迈过湿润路灯光圈",
        os.path.join(OUT_FRAMES, "v5_050_shadow_walk_smooth.jpg"),
        "1K",
        ["SC06"],
        f"{STYLE} {MONSTER_RULE} 极具压迫感的贴地低角度惊悚特写：深夜潮湿反光的{ref('SC06')}空寂小镇柏油路上，"
        f"惨白孤灯投下冰冷湿润的光圈，一团纯粹深黑如浓墨凝结、彻底光滑无毛、绝无兽爪与腿毛的非人暗影双腿与下身轮廓"
        f"正沉重无声地缓缓迈过湿润柏油路面，暗影边界微微浮散一缕极淡深黑雾气，在湿漉漉的地面拖出修长漆黑的倒影。"
    ),
    (
        "V5_102_妈妈空床与头顶亮黄1冰冷反差",
        os.path.join(OUT_FRAMES, "v5_102_bed_vs_yellow1_contrast.jpg"),
        "1K",
        ["C01", "SC11"],
        f"{STYLE} 极度震撼、无需台词的A24心理惊悚纵深反差中景：苍白冰冷的清晨灰蓝光线洒满{ref('SC11')}妈妈空荡荡的卧室，"
        f"画面右侧纵深清晰展现妈妈那张棉被凌乱掀开、冰冷空无一人的双人空床与孤寂枕头；"
        f"画面左侧前景中，参考{ref('C01')}的14岁少年僵立在卧室门框与床边之间，面无血色、瞳孔骤缩、呆滞冰冷，正僵硬微抬视线看向自己上方——"
        f"他黑发发顶正上方约10cm处，那枚极其明亮刺眼的亮黄色自发光立体数字“1”依然孤零零亮在惨白灰冷的空气中，"
        f"“空荡无人的妈妈空床”与“依然刺眼亮着的黄色1”同框形成令人脊背发凉的极致视觉反差。"
    ),
    (
        "V5_108_纯黑暗影怪物直接走近拉开妈妈木椅",
        os.path.join(OUT_FRAMES, "v5_108_monster_approach_chair.jpg"),
        "1K",
        ["SC04", "P04"],
        f"{STYLE} {MONSTER_RULE} 极度窒息的低角度惊悚中近景：在{ref('SC04')}深夜漆黑仅剩餐桌上方微弱昏黄玻璃吊灯的餐厅里，"
        f"一团高达两米、彻底无毛、表面光滑如吸光纯黑浓墨与微淡黑雾构成的非人暗影怪物，正直接从餐桌对面深邃黑暗中无声走了过来；"
        f"它漆黑修长光滑的暗影手掌已经稳稳搭在妈妈平时坐的那把旧实木餐椅椅背上，正把参考{ref('P04')}的旧实木餐椅沿着木地板沉重向后拉开，"
        f"木椅脚在暗木地板上拖出清晰的摩擦划痕；画面中绝对没有任何发光数字、霓虹文字或多余物体。"
    ),
    (
        "V5_109_纯黑暗影在餐桌对面缓缓压境落座",
        os.path.join(OUT_FRAMES, "v5_109_monster_standing_opposite.jpg"),
        "1K",
        ["SC04"],
        f"{STYLE} {MONSTER_RULE} 窒息压迫的深夜暗光中近景：在{ref('SC04')}极暗老旧餐厅餐桌对面，"
        f"那团高达两米、彻底无毛、纯黑如浓墨阴影凝聚、轮廓光滑洁净无毛发的人形暗影怪物已经拉开妈妈的实木餐椅，"
        f"高大幽深的纯黑身躯正从昏黄玻璃吊灯光圈边缘缓缓俯压下来准备落座，浓黑剪影几乎吞噬了半边黑暗背景（不露具体五官，绝无兽毛、长发与任何发光数字），"
        f"前方旧木餐桌桌面泛着微弱压抑的琥珀残光。"
    ),
    (
        "V5_112_终极越肩无毛纯黑暗影端坐妈妈椅子",
        os.path.join(OUT_FRAMES, "v5_112_monster_seated_smooth.jpg"),
        "1K",
        ["C01", "SC04", "P01"],
        f"{STYLE} {MONSTER_RULE} 全片终极恐怖越肩镜头：前景左侧是参考{ref('C01')}的14岁少年僵直颤栗的深藏青夹克背影与黑框眼镜侧后轮廓"
        f"（发顶正上方清晰悬浮着刺眼亮黄色自发光数字“1”）；深暗旧木餐桌正中孤弱的琥珀玻璃吊灯光圈下，摆着参考{ref('P01')}的青花瓷汤碗、汤里最后一颗小肉丸与放在碗旁的旧银汤勺；"
        f"餐桌正对面妈妈的实木餐椅上，那团高达两米、彻底无毛、光滑深黑如浓墨阴影凝聚（边缘仅带极淡黑雾、绝无任何毛发长毛绒毛）的非人暗影怪物正稳稳端坐着，"
        f"纯黑无五官的头部正中亮着两粒极小、针尖般冰冷的微光白眸，死死越过肉丸凝视着少年。"
    ),
    (
        "V5_113_终极压轴无毛纯黑暗影诡异微笑",
        os.path.join(OUT_FRAMES, "v5_113_monster_smile_smooth.jpg"),
        "1K",
        ["SC04"],
        f"{STYLE} {MONSTER_RULE} 极度克制、令人毛骨悚然的A24心理惊悚终极面部大特写：在{ref('SC04')}深夜浓稠如墨的餐桌对面深邃阴影中，"
        f"仅有上方复古玻璃吊灯暗影与下方极微弱桌面琥珀余光，勾勒出那庞大、彻底无毛、表面完全光滑洁净如吸光黑墨与浓暗雾影构成的怪物头部与肩颈剪影"
        f"（绝对禁止任何头发、绒毛、逆光毛边或毛茸茸的轮廓，轮廓必须光滑深黑如墨影）；"
        f"浓黑如无底深渊的面部正中，唯独亮着两粒极小冰冷的微光眼眸死死直视镜头，下方嘴部在纯黑暗影中极其克制地缓缓勾起一抹清晰可辨、令人不寒而栗的诡异上扬微笑弧度。"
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
    print(f"\nV5 FRAMES SUMMARY: {ok}/{len(JOBS)} succeeded.")
    for n, s, _ in results:
        if not s:
            print(f"  FAILED: {n}")


if __name__ == "__main__":
    main()
