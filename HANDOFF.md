# 《归零》项目完整交接文档（HANDOFF）

> **交接日期**：2026-12-12  
> **当前最新定稿版本**：**v6 电影节奏与呼吸停顿版**（12 场戏 / 120 镜表片合一 / 4 分 51 秒 / 4:3 复古电影画幅）  
> **项目根目录**：本交接文档所在仓库根目录（`guiling-film-workbench/`）  
> **公开协作仓库**：https://github.com/huangbai-AI/guiling-film-workbench（已同步推送至最新 `main`）  
> **在线审片工作台**：本地运行 `python3 server.py --port 8800` 后访问 `http://127.0.0.1:8800`

---

## 一、项目全貌与当前所处阶段

### 1. 商业与创作背景
本项目是 **黄白合作视频（方向 1：剧情微电影 ＋ 模型实操拆解）** 的核心制作工程，整条成片由两大块组成：
1. **前半段（核心重头戏）：4:3 复古心理悬疑微电影《归零》**（改编自网络故事《没人喜欢就会消失的小镇》，现已定稿至 **v6 12 场 / 120 镜，总长 4 分 51 秒**；按每场 ≤ 40 秒自然切分，适配单次最长 45 秒视频直出与分场拼接）。
2. **后半段（待短片定稿后收口）：黄白真人出镜口播实操拆解**（初稿在 `docs/drafts/dir1_part1_script.md`，用户明确要求“等短片定下来后再精简后半段讲解”，目前暂未展开重修）。

### 2. 当前精确进度仪表盘

| 阶段模块 | 当前状态 | 交付物与说明 |
|---|---|---|
| **故事剧本与结构定稿** | ✅ **100% 完成** | 12 场戏 / 120 镜完整文学剧本 `docs/《归零》完整电影剧本.txt`（历经 v1→v6 六轮审片迭代） |
| **26 项 2K 设定资产库** | ✅ **100% 完成** | 7 位角色三视图（左大脸特写＋右遮脸三视图）＋ 15 张空场景与空间锚点图 ＋ 4 项道具特写（全部已在 LibTV 画布锁定） |
| **120 镜静态分镜图** | ✅ **100% 完成** | 4:3 复古实拍质感全 120 镜单图（含 S03 丰盛吃饭剩盘、S11 空床反差、全片统一无毛纯黑怪物、S12 9 镜显式快切） |
| **22 轨声音与配音库** | ✅ **100% 完成** | S01 前 24.04s 原片原声 ＋ 8 首定制分段配乐 ＋ 14 轨拟音/惊悚音效 ＋ 全部多角色修订配音 |
| **静态分镜演示成片（v6）** | ✅ **100% 完成（待用户审看反馈）** | `guiling_cinema_v6.mp4`（4 分 51 秒，137 次切换，含 22 处克制缓慢推拉、急慢反差与长停顿，音画误差 `0.0000s`） |
| **极简五列审片工作台** | ✅ **100% 完成并同步 v6** | `index.html` + `data.js`（120 镜表片合一，校准每镜精准时长，内嵌逐镜 `【原生音效】` 视频提示词） |
| **动态 AI 视频正式生成** | ⏸️ **尚未启动（下一任核心任务）** | 严禁擅自下单！需等用户确认 v6 节奏版后，先报 12 场具体参数与预估积分，获批后再执行 |
| **方向 1 后半段口播精简** | ⏸️ **挂起待收口** | 已有初稿 `docs/drafts/dir1_part1_script.md`，待短片确认后按最新 12 场 4 分 51 秒同步数据并精简讲解 |

---

## 二、项目文件夹完整目录地图

```text
guiling-film-workbench/
├── HANDOFF.md                          # ★ 本交接文档（下一任请先读此文件）
├── README.md                           # 公开仓库说明与版本演进总表
├── guiling_cinema_v6.mp4               # ★ 最新 v6 电影节奏呼吸版成片（4分51秒，45MB）
├── guiling_cinema_v5.mp4               # v5 120镜表片合一对照版（4分29秒）
├── guiling_cinema_v4.mp4               # v4 65处批改导演重构版（4分38秒）
├── guiling_cinema_v3.mp4               # v3 惊悚快切对照版（5分21秒）
├── guiling_cinema_v2.mp4               # v2 极简去旁白对照版（4分55秒）
├── guiling_fine_v1.mp4                 # v1 初版精细版（5分12秒）
├── guiling_rough_v1.mp4                # 首轮粗分镜版（3分37秒）
│
├── index.html                          # ★ 极简五列批改工作台（截图/台词/画面/精细提示词/备注）
├── workbench_full.html                 # 完整多标签工作台（可看26项资产库与22轨音频试听）
├── data.js                             # ★ 120 镜 v6 核心数据（含每镜时长、资产引用与原生音效提示词）
├── app.js / styles.css / server.py     # 工作台前端逻辑、样式与本地保存服务（端口 8800）
├── review_state.json                   # 本地审片自动保存状态（不入 Git；换版本自动按 dataVersion 隔离）
│
├── build_guiling_cinema_v6.py          # ★ v6 最新并行合成脚本（含 2x 超采样微推拉与片段缓存）
├── sync_v6_project.py                  # ★ 将 v6 时间轴同步至 data.js、剧本 TXT 与 timeline_v6.json
├── gen_v5_frames.py / gen_v5_audio.py  # v5 重绘 9 图与重录 6 条配音脚本（内含 LibTV 节点映射）
├── gen_v4_frames.py / gen_v4_audio.py  # v4 14 图 + SC03 锚点图 + 40 配音 + 4 拟音生成脚本
├── gen_phase1_assets.py / gen_fine_*.py / gen_cinema_*.py / gen_6_bgms.py  # 早期全套资产生成脚本
│
├── assets/
│   ├── char_scene/                     # ★ 7 张角色设定图（C01–C07）＋ 15 张空场景与锚点图（SC01–SC14 + SC03_anchor）
│   ├── props/                          # ★ 4 张 2K 道具特写图（P01–P04）
│   ├── frames_v5/                      # 9 张 v5 精修新镜（吃饭剩盘、无毛纯黑怪物、空床反差、怪物拉椅）
│   ├── frames_v4/                      # 14 张 v4 新增/重绘关键镜
│   ├── frames_fine/                    # 108 张基础 4:3 精细分镜图
│   ├── bgm/                            # ★ 8 首定制纯器乐配乐（bgm_01–bgm_08，含 BGM08 惊悚高潮）
│   ├── sfx/                            # ★ 14 轨电影拟音与惊悚音效（Seed Audio 1.5）
│   └── vo/ vo_fine/ vo_cinema/ vo_v4/ vo_v5/  # S01 原片 24.04s 原声（vo/s01_ref_original_24s.wav）＋ 全部配音
│
└── docs/
    ├── 《归零》完整电影剧本.txt         # ★ 最新 v6 12 场 / 120 镜完整剧本（带每镜精准时长与节奏备注）
    ├── production_master_plan.md       # ★ 最新 v6 总控进度表与 12 场节奏设计总览
    ├── timeline_v6.json                # ★ v6 精确到帧的时间轴（含每镜 t0/t1/dur/motion）
    ├── timeline_v5.json / v4 / v3      # 历史版本时间轴对照
    ├── conversation_history.md         # ★ 完整脱敏创作决策记录（已更新至最新 v6）
    ├── conversation_transcript_sanitized.jsonl  # 结构化脱敏对话轨迹
    └── drafts/
        ├── dir1_part1_script.md        # ★ 方向 1 后半段口播脚本初稿（待短片确认后精简同步）
        ├── dir1_part2_screenplay_and_assets.md  # 初版 24 镜剧本与资产策划
        ├── dir1_part3_segmentation_and_opening.md  # 初版 45s 切分与开场方案
        └── v4_approved_implementation_plan.md   # 用户审批过的 v4 导演重构方案
```

---

## 三、已锁定的 26 项 2K 设定资产与 LibTV 节点速查表

所有设定资产已保存在专属 LibTV 画布 `8f26707594ce426196b051206d4fdd11`（`https://www.liblib.tv/canvas?projectId=8f26707594ce426196b051206d4fdd11`）。下一任如需补图或局部返修，**请务必直接引用以下原始锁定节点（不要用 AI 生成的分镜图二次叠生，避免画面变脏）**：

### 1. 角色资产（7 位，均符合“左大脸特写＋右中性灰遮脸三视图”标准）
| 代号 | 角色 | 本地文件 | LibTV 节点 ID |
|---|---|---|---|
| `@C01` | 14 岁少年主角（深藏青夹克、中分黑发、黑框眼镜、头顶亮黄“1”） | `assets/char_scene/C01_hero_14yo.png` | `i-9z4FC0PVh8` |
| `@C02` | 48 岁妈妈（米白针织开衫、浅灰围裙；外出无围裙） | `assets/char_scene/C02_mom_48yo.png` | `i-EZosFbrpGm` |
| `@C03` | 归零风衣男（序幕街头路人） | `assets/char_scene/C03_zero_man.png` | `i-JU8VbdvvgE` |
| `@C04` | 14 岁同班少年西奥（栗棕卷发、砖红毛衣） | `assets/char_scene/C04_theo_14yo.png` | `i-Y8B0RmB1vJ` |
| `@C05` | 70 岁邓恩先生（病床老人） | `assets/char_scene/C05_mr_dunn_70yo.png` | `i-1LlwcamAeR` |
| `@C06` | 70 岁邓恩太太（细金丝老花镜） | `assets/char_scene/C06_mrs_dunn_70yo.png` | `i-29EPEPfpsv` |
| `@C07` | 52 岁镇长（市政厅广场演讲） | `assets/char_scene/C07_mayor_50yo.png` | `i-5GXc33y3IR` |

### 2. 空场景与空间锚点（15 张）
| 代号 | 场景 | 本地文件 | LibTV 节点 ID |
|---|---|---|---|
| `@SC01` | 阴天小镇主街与公交站 | `assets/char_scene/SC01_town_street_busstop.jpg` | `i-hTVo6d6M7x` |
| `@SC02` | 清晨空床 | `assets/char_scene/SC02_morning_empty_bed.png` | `i-7uWVyifEHA` |
| `@SC03` | 学校复古食堂 | `assets/char_scene/SC03_school_cafeteria.jpg` | `i-qPiNiohdiy` |
| `@SC03_ANCHOR` | **食堂全景站位锚点图**（锁定主角在左侧靠窗首张单桌） | `assets/char_scene/SC03_cafeteria_layout_anchor.jpg` | （本地已存 2K 图） |
| `@SC04` | 家中琥珀暖灯旧木餐厅 | `assets/char_scene/SC04_home_dining_clean.png` | `i-5wBlz2UAMP` |
| `@SC05` | 邻居木屋街景与窗帘 | `assets/char_scene/SC05_neighbor_houses_curtain.png` | `i-V56yHppROg` |
| `@SC06` | 深夜湿润路灯空街（高空/地面） | `assets/char_scene/SC06_night_street_overhead.png` | `i-mzinRTD543` |
| `@SC07` | 深夜白纱卧室窗 | `assets/char_scene/SC07_bedroom_night_window.jpg` | `i-Sn3p4vaztK` |
| `@SC08` | 深秋落叶长街 / 空城长街 | `assets/char_scene/SC08_autumn_long_street.png` | `i-YjfonKhRMx` |
| `@SC09` | 深秋冷雾自家门廊 | `assets/char_scene/SC09_home_porch_dusk.png` | `i-YGqhulTT8e` |
| `@SC10` | 昏暗客厅与深绿入户门玄关 | `assets/char_scene/SC10_dim_living_room.png` | `i-nuanaqkMzy` |
| `@SC11` | 清晨妈妈空卧室与门框 | `assets/char_scene/SC11_mom_empty_bed_doorway.png` | `i-Ywxu7XAarI` |
| `@SC12` | 中学灰绿储物柜走廊 | `assets/char_scene/SC12_school_hallway_lockers.png` | `i-IgKLtck99y` |
| `@SC13` | 邓恩家病床卧室 | `assets/char_scene/SC13_dunn_bedroom_sickbed.png` | `i-XxuUQde3DO` |
| `@SC14` | 市政厅红砖钟楼广场 | `assets/char_scene/SC14_townhall_square.png` | `i-VCOxEC621V` |

### 3. 核心道具特写（4 项）
| 代号 | 道具 | 本地文件 | LibTV 节点 ID |
|---|---|---|---|
| `@P01` | 青花瓷汤碗与 3cm 小巧家常肉丸 | `assets/props/P01_soup_bowl_meatball.jpg` | `i-FX0OtmjhQV` |
| `@P02` | 邓恩太太细金丝老花镜 | `assets/props/P02_mrs_dunn_glasses.jpg` | `i-LHjvfiECsF` |
| `@P03` | 麻绳牛皮纸烤曲奇小盒 | `assets/props/P03_kraft_cookie_box.jpg` | `i-GUKoD5yR9b` |
| `@P04` | 老式实木餐椅腿与旧木地板划痕 | `assets/props/P04_wooden_chair_legs.jpg` | `i-JR9a4PR8C6` |

---

## 四、已确认的硬性创作定论与防踩坑红线（下一任务必遵守）

1. **怪物视觉铁律（v5 全片统一）**：
   - 怪物是一团两米高的**纯粹浓黑、彻底光滑无毛**的凝实暗影/黑雾人形黑影，边缘仅带极淡微烟；**严禁出现任何兽毛、长发、逆光毛边、绒毛或动物爪子**。
   - S12 终局已**彻底取消“空椅自行滑开”设定**，改为黑暗中无毛纯黑怪物直接走近、伸暗影手抓住妈妈的实木椅拉开并坐下。
2. **头顶数字规范**：
   - 主角头顶永远为**亮黄色自发光“1”**（仅 S08–S09 友谊期间短暂变亮黄“2”）；
   - 妈妈与他人为**冷白色**；归零瞬间炸成**刺眼猩红色“0”**；
   - S05 邓恩太太归零采用“方案 B 留白”（不刻意在台词里解释为什么她也会归零，留给观众想象空间）；
   - S11 镜 101 严禁加回“原来，这个 1，不是妈妈”这类说教台词，保持“妈妈空床 vs 头顶亮黄 1”的纯静默视觉反差。
3. **S01 开头原声沿用**：
   - 前 24.04 秒（镜 001–010）继续沿用 `assets/vo/s01_ref_original_24s.wav` 的原声节奏与声音质感。
4. **AI 动态视频生成前的绝对红线**：
   - **必须先报参数和积分获批再生成**：动用即梦 / LibTV / HappyWan 生成动态视频前，必须先列出 12 场戏具体参数（画幅 4:3、单场时长 ≤ 40s、选用模型、分辨率、是否先出低清试片、每场参考资产清单）和预计积分消耗（尤其累计超 1000 积分务必提醒确认）。
   - **资产优先输入，不塞分镜图作首尾帧**：优先把 `assets/char_scene/`（角色＋空场景＋锚点图）和 `assets/props/` 作为参考图输入，把镜头设计、构图与动作写在提示词里交给视频模型演绎；除非用户当次明确要求，否则不要把 120 张静态分镜图直接硬塞作首尾帧。
   - **原生声音默认开启**：所有支持声音生成的视频模型务必开启原生声音，直接复用 `data.js` 里每镜的 `【原生音效】` 描述让模型随画面生成对白与拟音，只在提示词里限制不要模型自带背景音乐；严禁擅自静音或删掉模型生成的原始音轨（保留原片供用户挑选）；后期再统一铺设 `assets/bgm/` 8 首分段配乐并保留 5 处静音卡点。
   - **平台偏好**：Seedance 系列优先用即梦工具，其次 LibTV；浏览器交互优先使用 Ego Lite（`ego-browser`）并沿用登录态，任务结束务必关闭任务空间（`await task.finish({ keep: [] })`）。
5. **代码与公共仓库卫生**：
   - `build_cinema_v*/`、`review_state.json` 已列入 `.gitignore`，切勿把中间编码缓存、私密路径、密钥或超过 50MB 的单文件推到公开仓库 `huangbai-AI/guiling-film-workbench`。

---

## 五、下一任可直接接手的 3 条工作路径

请根据用户看完 `guiling_cinema_v6.mp4` 后的最新反馈，按对应路径推进：

### 路径 A：如果用户还要微调局部节奏、停顿或单镜画面/台词
1. 若用户直接在工作台（`http://127.0.0.1:8800`）做了修改，先对比 `review_state.json` 与 `data.js` 提取改动点；
2. 只需调时长/停顿/推拉/音效：直接改 `build_guiling_cinema_v6.py`（有 `.spec` 智能缓存，只重编变动段，极快），运行 `python3 build_guiling_cinema_v6.py && python3 sync_v6_project.py`；
3. 若要重画单张图或重录单句配音：参考 `gen_v5_frames.py` / `gen_v5_audio.py`，务必用原始锁定节点 ID 生成（不要叠生 AI 图），抽帧/听音复核后再重跑构建并推送 GitHub。

### 路径 B：如果用户认可 v6，正式进入“12 场动态 AI 视频生成”（大概率是下一步！）
1. 按 12 场戏自然切分（S01–S12，每场均 ≤ 40 秒），将 `data.js` 中每场的零散分镜提示词汇总编排为 **12 条完整单场长镜头/连镜动态视频提示词**（完整保留 v6 的节奏停顿、跨场 J-Cut 预留尾帧、无毛纯黑怪物形态铁律及每镜 `【原生音效】`）；
2. 准备一份清晰确认表发给用户：**逐场时长、选用平台与模型（优先确认用户要用即梦 Seedance 还是快乐小马 HappyWan Prime）、分辨率（建议先选 1–2 场重点戏如 S02 或 S12 出低清试片验证质感）、参考资产图清单（仅角色/空场景/道具图）、预计总积分消耗**；
3. 获得用户明确确认后，再逐场生成、审片、局部修复，最后回剪音轨与 8 首分段配乐成终片。

### 路径 C：收尾方向 1 后半段口播脚本
1. 读取 `docs/drafts/dir1_part1_script.md`；
2. 按照用户之前的要求（“整体不用大改，后半段讲解更精简一点”）并遵循黄白口语习惯（第一人称实操、直呼观众“你”、多用短句、绝不使用“接得住/不会串”等生硬说法），把旧草稿中“3 分钟 24 镜”的描述更新为最新定稿的 12 场真实创作过程（可重点讲“左大脸＋遮脸三视图”“用空场景＋空间锚点图跑长镜头”“局部修改救场”与“靠停顿节奏和静音卡点做电影感”）。

---

## 六、常用本地一键命令速查

```bash
# 进入项目根目录（guiling-film-workbench）
cd guiling-film-workbench

# 启动（或检查）本地审片工作台（端口 8800）
python3 server.py --port 8800

# 修改节奏或音效后快速重建 v6 成片并同步工作台与剧本（支持智能缓存＋4线程并行）
python3 build_guiling_cinema_v6.py && python3 sync_v6_project.py

# 校验前端语法
node --check app.js && node --check data.js
```
